"""stall-guard — дожимает ход, когда модель объявила следующее действие и остановилась.

Language-agnostic (ru/en verified, more via config): a local, offline replacement for the
network-scored `turn-completion-nudge`.
"""

from __future__ import annotations

import logging

try:
    from . import hooks
except ImportError:  # flat import (tests, dev)
    import hooks

logger = logging.getLogger(__name__)


def register(ctx) -> None:
    hooks.init(ctx)
    ctx.register_hook("pre_verify", hooks.on_pre_verify)
    ctx.register_hook("post_llm_call", hooks.on_post_llm_call)
    logger.debug("stall-guard registered (pre_verify + post_llm_call)")
