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
DEFAULT_MAX_NUDGES = 2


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
    text = str(_cfg(ctx, "nudge_text", DEFAULT_NUDGE) or "").strip()
    return NUDGE_PREFIX + " " + text if text else NUDGE_PREFIX


class State:
    """Счётчик подряд идущих дожатий. Один на процесс: хуки зовутся из разных потоков."""

    def __init__(self) -> None:
        self.chain = 0
        self.fired = 0

    def reset(self) -> None:
        self.chain = 0

    def bump(self) -> None:
        self.chain += 1
        self.fired += 1


STATE = State()


# --------------------------------------------------------------------------- seam 1
def on_pre_verify(ctx=None, *, final_response: str = "", attempt: int = 0, model: str = "", **_):
    """pre_verify: продолжить ход, если модель анонсировала действие вместо вызова."""
    try:
        ctx = ctx if ctx is not None else _CTX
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


# --------------------------------------------------------------------------- seam 2
def _tool_calls_in_turn(conversation_history) -> int:
    count = 0
    for msg in reversed(list(conversation_history or [])):
        if not isinstance(msg, dict):
            continue
        if msg.get("role") == "user":
            break
        if msg.get("role") == "assistant" and msg.get("tool_calls"):
            count += len(msg["tool_calls"])
    return count


def on_post_llm_call(ctx=None, *, assistant_response: str = "", user_message: str = "",
                     conversation_history=None, session_id: str = "", model: str = "",
                     platform: str = "", **_):
    """post_llm_call: инжект «продолжай» для ходов, куда pre_verify не достаёт.

    Fail-open и молчаливый: если инжект запрещён или недоступен — просто ничего не делает.
    """
    try:
        ctx = ctx if ctx is not None else _CTX
        mode = str(_cfg(ctx, "mode", "both")).strip().lower()
        if mode == "pre_verify":
            return None
        languages = _languages(ctx)
        if str(user_message or "").strip().startswith(NUDGE_PREFIX):
            # этот ход уже запущен нашим нуджем — считаем длину цепочки
            if STATE.chain >= _max_nudges(ctx):
                return None
        else:
            # настоящий ход пользователя — цепочка начинается заново
            STATE.reset()
        if not announces_action(assistant_response, languages):
            return None
        if _tool_calls_in_turn(conversation_history) == 0:
            # ход вообще без инструментов — это ответ на вопрос, не обрыв
            return None
        inject = getattr(ctx, "inject_message", None) if ctx is not None else None
        if not callable(inject):
            return None
        if inject(_nudge_text(ctx)):
            STATE.bump()
            logger.info(
                "stall-guard: injected continue (lang=%s, chain=%d, session=%s, model=%s)",
                matched_language(assistant_response, languages), STATE.chain, session_id or "?", model or "?",
            )
        else:
            logger.debug("stall-guard: host refused the injection (needs allow_gateway_injection)")
        return None
    except Exception:
        logger.exception("stall-guard: post_llm_call failed open")
        return None


def on_session_start(**_):
    STATE.reset()
    return None
