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
    hooks.STATE.reset()
    hooks.STATE.fired = 0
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
    assert hooks.on_pre_verify(final_response=text, attempt=1) is not None
    assert hooks.on_pre_verify(final_response=text, attempt=2) is None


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
                           conversation_history=_history())
    assert hooks.STATE.chain == 1
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message=nudge,
                           conversation_history=_history())
    assert len(ctx.injected) == 1        # второй подряд не ставим


def test_post_llm_call_real_user_turn_resets_chain():
    ctx = FakeCtx({"max_nudges": 1})
    hooks.init(ctx)
    hooks.STATE.bump()
    hooks.on_post_llm_call(assistant_response=samples.RU_STALL[0], user_message="новая задача",
                           conversation_history=_history())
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
                           conversation_history=_history())
    assert hooks.STATE.chain == 0
