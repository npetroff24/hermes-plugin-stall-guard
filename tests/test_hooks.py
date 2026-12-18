"""Хуки: pre_verify и post_llm_call на фейковом PluginContext."""

import pytest

import samples
import hooks


class FakeCtx:
    def __init__(self, config=None, inject_ok=True):
        self.config = config or {}
        self.inject_ok = inject_ok
        self.injected = []

    def get_config(self, key, default=None):
        return self.config.get(key, default)

    def inject_message(self, content, role="user", **kw):
        self.injected.append(content)
        return self.inject_ok


@pytest.fixture(autouse=True)
def _fresh(tmp_path):
    hooks.STATE.clear()
    hooks.STATE.fired = 0
    hooks._REFUSAL_WARNED.clear()
    yield
    hooks.init(None)


# ---------------------------------------------------------------- seam 1: pre_verify
@pytest.mark.parametrize("text", samples.RU_STALL)
def test_pre_verify_continues(text):
    hooks.init(FakeCtx())
    r = hooks.on_pre_verify(final_response=text, attempt=0, model="muse-ember-1.1-free")
    assert isinstance(r, dict) and r["action"] == "continue"
    assert r["message"].startswith(hooks.NUDGE_PREFIX)


@pytest.mark.parametrize("text", samples.RU_ANSWER)
def test_pre_verify_ignores_answers(text):
    hooks.init(FakeCtx())
    assert hooks.on_pre_verify(final_response=text, attempt=0) is None


def test_pre_verify_attempt_cap():
    hooks.init(FakeCtx())
    text = samples.RU_STALL[0]
    assert hooks.on_pre_verify(final_response=text, attempt=4) is not None   # дефолт теперь 5
    assert hooks.on_pre_verify(final_response=text, attempt=5) is None


def test_pre_verify_respects_language_config():
    hooks.init(FakeCtx({"languages": "en"}))
    assert hooks.on_pre_verify(final_response=samples.RU_STALL[0], attempt=0) is None
    assert hooks.on_pre_verify(final_response="Closed. I will now write it.", attempt=0) is not None


def test_pre_verify_fails_open():
    class Boom:
        def get_config(self, *a, **k):
            raise RuntimeError("boom")

    hooks.init(Boom())
    r = hooks.on_pre_verify(final_response=samples.RU_STALL[0], attempt=0)
    # главное — хук не падает; результат может быть None (настройки недоступны) или continue
    assert r is None or r.get("action") == "continue"


# ---------------------------------------------------------------- seam 2: post_llm_call
def _history(tool_calls=1):
    return [
        {"role": "user", "content": "сделай"},
        {"role": "assistant", "content": "", "tool_calls": [{}] * tool_calls},
        {"role": "tool", "content": "ok"},
    ]


def test_post_llm_call_injects_after_tool_work():
    ctx = FakeCtx()
    hooks.init(ctx)
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message="сделай",
                           conversation_history=_history(), session_id="s1")
    assert len(ctx.injected) == 1 and ctx.injected[0].startswith(hooks.NUDGE_PREFIX)


def test_post_llm_call_nudges_turn_without_tools():
    """Реальный случай (jino, 09.12 20:02): «ок» → «Понял… Сначала посмотрю, как устроен X» → стоп."""
    ctx = FakeCtx()
    hooks.init(ctx)
    hooks.on_post_llm_call(
        assistant_response="Понял: скилл создаёт наши лендинги с именным адресом сам, без тарифа. "
                           "Сначала посмотрю, как сейчас устроен платный доступ и создание сайтов.",
        user_message="ок",
        conversation_history=[{"role": "user", "content": "ок"}])
    assert len(ctx.injected) == 1


def test_post_llm_call_ignores_plain_answer_without_tools():
    ctx = FakeCtx()
    hooks.init(ctx)
    hooks.on_post_llm_call(assistant_response="Готово. Файл лежит в папке.", user_message="привет",
                           conversation_history=[{"role": "user", "content": "привет"}])
    assert ctx.injected == []


def test_post_llm_call_chain_cap():
    ctx = FakeCtx({"max_nudges": 1})
    hooks.init(ctx)
    nudge = hooks.NUDGE_PREFIX + " continue"
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message="сделай",
                           conversation_history=_history(), session_id="A")
    assert hooks.STATE.chain(hooks.State.key("A")) == 1
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message=nudge,
                           conversation_history=_history(), session_id="A")
    assert len(ctx.injected) == 1        # второй подряд в этой же сессии не ставим


def test_post_llm_call_real_user_turn_resets_chain():
    ctx = FakeCtx({"max_nudges": 1})
    hooks.init(ctx)
    hooks.STATE.record_sent(hooks.State.key("A"))
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message="новая задача",
                           conversation_history=_history(), session_id="A")
    assert len(ctx.injected) == 1


def test_post_llm_call_mode_pre_verify_only():
    ctx = FakeCtx({"mode": "pre_verify"})
    hooks.init(ctx)
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message="x",
                           conversation_history=_history())
    assert ctx.injected == []


def test_post_llm_call_survives_host_refusal():
    ctx = FakeCtx(inject_ok=False)
    hooks.init(ctx)
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message="x",
                           conversation_history=_history(), session_id="A")
    assert hooks.STATE.chain(hooks.State.key("A")) == 0


def test_host_refusal_warns_once_with_the_command(caplog):
    """Отказ хоста раньше уходил в debug, и дожатие молча не работало: первый — WARNING с командой."""
    ctx = FakeCtx(inject_ok=False)
    hooks.init(ctx)
    for session in ("A", "B"):
        hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message="x",
                               conversation_history=_history(), session_id=session)
    warnings = [r for r in caplog.records if r.levelname == "WARNING" and r.name == hooks.logger.name]
    assert len(warnings) == 1
    assert "allow_gateway_injection true" in warnings[0].getMessage()


# ---------------------------------------------------------------- замечания ревью PR #166911
def test_mode_inject_disables_pre_verify_seam():
    """Замечание 1: mode=inject должен выключать pre_verify."""
    hooks.init(FakeCtx({"mode": "inject"}))
    assert hooks.on_pre_verify(final_response=samples.RU_STALL[0], attempt=0) is None


def test_mode_pre_verify_still_works_for_pre_verify():
    hooks.init(FakeCtx({"mode": "pre_verify"}))
    assert hooks.on_pre_verify(final_response=samples.RU_STALL[0], attempt=0) is not None


def test_chain_is_per_session_not_process_global():
    """Замечание 2: тихий ход в сессии B не должен продлевать бюджет сессии A."""
    ctx = FakeCtx({"max_nudges": 1})
    hooks.init(ctx)
    nudge = hooks.NUDGE_PREFIX + " continue"
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message="задача A",
                           conversation_history=_history(), session_id="A")
    assert len(ctx.injected) == 1
    # сессия B: обычный ход, нудж не нужен — раньше это сбрасывало счётчик A
    hooks.on_post_llm_call(assistant_response="Готово.", user_message="привет",
                           conversation_history=_history(), session_id="B")
    # теперь A пытается дожать второй раз, уже будучи на нашем нудже
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message=nudge,
                           conversation_history=_history(), session_id="A")
    assert len(ctx.injected) == 1, "сессия A превысила свой лимит"
    # а у сессии B свой бюджет — её анонс дожимается
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message="задача B",
                           conversation_history=_history(), session_id="B")
    assert len(ctx.injected) == 2


def test_blank_nudge_text_falls_back_to_builtin():
    """Замечание 3: пустой nudge_text не должен превращать нудж в один префикс."""
    ctx = FakeCtx({"nudge_text": ""})
    hooks.init(ctx)
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message="x",
                           conversation_history=_history(), session_id="A")
    assert len(ctx.injected) == 1
    msg = ctx.injected[0]
    assert msg.startswith(hooks.NUDGE_PREFIX)
    assert hooks.DEFAULT_NUDGE.strip() in msg
    assert len(msg) > len(hooks.NUDGE_PREFIX) + 40


def test_one_idle_nudge_is_not_the_end():
    """Кейс jino 20:28: нудж → снова анонс без тулов → дожимаем ЕЩЁ раз (модель так работает)."""
    ctx = FakeCtx({"max_nudges": 5})
    hooks.init(ctx)
    nudge = hooks.NUDGE_PREFIX + " continue"
    no_work = [{"role": "user", "content": nudge},
               {"role": "assistant", "content": "Понял, продолжаю."}]
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message=nudge,
                           conversation_history=no_work, session_id="A")
    assert len(ctx.injected) == 1, "один холостой нудж не должен останавливать цепочку"


def test_two_idle_nudges_in_a_row_stop_the_chain():
    ctx = FakeCtx({"max_nudges": 5, "max_idle_nudges": 2})
    hooks.init(ctx)
    nudge = hooks.NUDGE_PREFIX + " continue"
    no_work = [{"role": "user", "content": nudge},
               {"role": "assistant", "content": "Понял, продолжаю."}]
    for _ in range(2):
        hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message=nudge,
                               conversation_history=no_work, session_id="A")
    assert len(ctx.injected) == 1


def test_progress_resets_the_idle_series():
    ctx = FakeCtx({"max_nudges": 5, "max_idle_nudges": 2})
    hooks.init(ctx)
    nudge = hooks.NUDGE_PREFIX + " continue"
    no_work = [{"role": "user", "content": nudge},
               {"role": "assistant", "content": "Понял, продолжаю."}]
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message=nudge,
                           conversation_history=no_work, session_id="A")     # idle=1
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message=nudge,
                           conversation_history=_history(), session_id="A")  # работа → idle=0
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message=nudge,
                           conversation_history=no_work, session_id="A")     # idle=1, ещё можно
    assert len(ctx.injected) == 3


def test_nudge_with_progress_keeps_going_until_cap():
    """Пока каждый нудж даёт работу — дожимаем до max_nudges."""
    ctx = FakeCtx({"max_nudges": 5})
    hooks.init(ctx)
    nudge = hooks.NUDGE_PREFIX + " continue"
    for _ in range(5):
        hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message=nudge,
                               conversation_history=_history(), session_id="A")
    assert len(ctx.injected) == 5
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message=nudge,
                           conversation_history=_history(), session_id="A")
    assert len(ctx.injected) == 5, "превышен предел цепочки"
