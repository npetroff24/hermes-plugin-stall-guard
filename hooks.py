"""Два шва Hermes, оба без правки ядра.

1. ``pre_verify`` — штатный способ продолжить ход: Hermes отдаёт финальный текст и принимает
   ``{"action": "continue", "message": ...}``. Работает только в ходах, где агент правил файлы
   (``_turn_file_mutation_paths`` непустой), зато без сети, без разрешений и без лишних запросов.
2. ``post_llm_call`` + ``ctx.inject_message`` — добивает остальные ходы: ставит в очередь
   сообщение «продолжай», и агент делает ещё один ход. Для gateway/desktop нужно разрешение
   ``plugins.entries.stall-guard.allow_gateway_injection: true``.

Оба пути ограничены: не больше ``max_nudges`` дожатий подряд, и собственная нудж-строка
узнаётся, чтобы цепочка не зациклилась.
"""

from __future__ import annotations

import logging
import threading

try:
    from .detect import announces_action, matched_language
except ImportError:  # flat import (tests, dev)
    from detect import announces_action, matched_language

logger = logging.getLogger(__name__)

NUDGE_PREFIX = "[stall-guard]"
_CTX = None


def init(ctx) -> None:
    """Запомнить PluginContext: invoke_hook не передаёт ctx в колбэк."""
    global _CTX
    _CTX = ctx

DEFAULT_NUDGE = (
    "[System: Continue now. Execute the required tool calls and only send your final answer "
    "after completing the task.]"
)
DEFAULT_LANGUAGES = ("ru", "en")
DEFAULT_MAX_NUDGES = 5


def _cfg(ctx, key: str, default):
    ctx = ctx if ctx is not None else _CTX
    try:
        if ctx is not None and hasattr(ctx, "get_config"):
            value = ctx.get_config(key, default)
            return default if value is None else value
    except Exception:  # fail-open: настройки не должны ломать хук
        logger.debug("stall-guard: cannot read config %s", key, exc_info=True)
    return default


def _languages(ctx) -> list[str]:
    raw = _cfg(ctx, "languages", ",".join(DEFAULT_LANGUAGES))
    if isinstance(raw, (list, tuple)):
        return [str(x).strip().lower() for x in raw if str(x).strip()]
    return [p.strip().lower() for p in str(raw).split(",") if p.strip()]


def _max_nudges(ctx) -> int:
    try:
        return max(0, int(_cfg(ctx, "max_nudges", DEFAULT_MAX_NUDGES)))
    except (TypeError, ValueError):
        return DEFAULT_MAX_NUDGES


def _nudge_text(ctx) -> str:
    # Явно пустой nudge_text — это «не задано», а не «дожать пустотой»: берём встроенный текст.
    text = str(_cfg(ctx, "nudge_text", DEFAULT_NUDGE) or "").strip() or DEFAULT_NUDGE
    return NUDGE_PREFIX + " " + text


def _mode(ctx) -> str:
    mode = str(_cfg(ctx, "mode", "both")).strip().lower()
    return mode if mode in ("both", "pre_verify", "inject") else "both"


class State:
    """Счётчики подряд идущих дожатий — отдельные для каждой сессии, под локом.

    Раньше это был один счётчик на процесс: тихий ход в сессии B сбрасывал цепочку сессии A
    и разрешал ей лишний нудж (замечание ревью PR #166911).
    """

    MAX_SESSIONS = 512

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._chains: dict[str, int] = {}
        self.fired = 0

    @staticmethod
    def key(session_id: str = "", platform: str = "") -> str:
        return (session_id or "").strip() or f"(no-session:{platform or 'unknown'})"

    def chain(self, key: str) -> int:
        with self._lock:
            return self._chains.get(key, 0)

    def reset(self, key: str) -> None:
        with self._lock:
            self._chains.pop(key, None)

    def bump(self, key: str) -> int:
        with self._lock:
            depth = self._chains.get(key, 0) + 1
            self._chains[key] = depth
            self.fired += 1
            if len(self._chains) > self.MAX_SESSIONS:
                for stale in list(self._chains)[: self.MAX_SESSIONS // 4]:
                    self._chains.pop(stale, None)
            return depth

    def clear(self) -> None:
        with self._lock:
            self._chains.clear()


STATE = State()


# --------------------------------------------------------------------------- seam 1
def on_pre_verify(ctx=None, *, final_response: str = "", attempt: int = 0, model: str = "", **_):
    """pre_verify: продолжить ход, если модель анонсировала действие вместо вызова."""
    try:
        ctx = ctx if ctx is not None else _CTX
        if _mode(ctx) == "inject":
            # mode: inject — дожимаем только дополнительным ходом, этот шов выключен
            return None
        languages = _languages(ctx)
        if attempt >= _max_nudges(ctx):
            return None
        if not announces_action(final_response, languages):
            return None
        logger.info(
            "stall-guard: narrated next step with no tool call (lang=%s, attempt=%d, model=%s) — nudging",
            matched_language(final_response, languages), attempt, model or "?",
        )
        return {"action": "continue", "message": _nudge_text(ctx)}
    except Exception:
        logger.exception("stall-guard: pre_verify failed open")
        return None


def _tool_calls_in_turn(conversation_history) -> int:
    """Сколько вызовов инструментов в завершившемся ходе (после последней реплики пользователя)."""
    count = 0
    for msg in reversed(list(conversation_history or [])):
        if not isinstance(msg, dict):
            continue
        if msg.get("role") == "user":
            break
        if msg.get("role") == "assistant" and msg.get("tool_calls"):
            count += len(msg["tool_calls"])
    return count


# --------------------------------------------------------------------------- seam 2
def on_post_llm_call(ctx=None, *, assistant_response: str = "", user_message: str = "",
                     conversation_history=None, session_id: str = "", model: str = "",
                     platform: str = "", **_):
    """post_llm_call: инжект «продолжай» для ходов, куда pre_verify не достаёт.

    Fail-open и молчаливый: если инжект запрещён или недоступен — просто ничего не делает.
    """
    try:
        ctx = ctx if ctx is not None else _CTX
        mode = _mode(ctx)
        if mode == "pre_verify":
            return None
        languages = _languages(ctx)
        key = State.key(session_id, platform)
        on_our_nudge = str(user_message or "").strip().startswith(NUDGE_PREFIX)
        if on_our_nudge:
            # Ход запущен нашим нуджем. Если он не дал НИ ОДНОГО вызова инструмента —
            # модель нас игнорирует, дожимать дальше бессмысленно (защита от цикла).
            if _tool_calls_in_turn(conversation_history) == 0:
                logger.info(
                    "stall-guard: nudge produced no tool calls — not nudging again (session=%s)",
                    session_id or "?",
                )
                return None
            # Иначе работа идёт: держим только общий предел подряд идущих дожатий.
            if STATE.chain(key) >= _max_nudges(ctx):
                logger.info(
                    "stall-guard: chain cap reached (%d) — not nudging again (session=%s)",
                    STATE.chain(key), session_id or "?",
                )
                return None
        else:
            # настоящий ход пользователя — цепочка ЭТОЙ сессии начинается заново
            STATE.reset(key)
        if not announces_action(assistant_response, languages):
            return None
        # Ход без инструментов тоже дожимаем: «ок» → «Понял… Сначала посмотрю, как устроен X» —
        # это обрыв, а не ответ (реальный случай на jino, 09.12 20:02). Защита от ложных — правило
        # детектора (глагол 1-го лица в последнем предложении) плюс лимит цепочки.
        inject = getattr(ctx, "inject_message", None) if ctx is not None else None
        if not callable(inject):
            return None
        if inject(_nudge_text(ctx)):
            depth = STATE.bump(key)
            logger.info(
                "stall-guard: injected continue (lang=%s, chain=%d, session=%s, model=%s)",
                matched_language(assistant_response, languages), depth, session_id or "?", model or "?",
            )
        else:
            logger.debug("stall-guard: host refused the injection (needs allow_gateway_injection)")
        return None
    except Exception:
        logger.exception("stall-guard: post_llm_call failed open")
        return None

