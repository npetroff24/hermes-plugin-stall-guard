"""Определение «анонса следующего действия» — без сети и без моделей.

Ответ считается анонсом, если он короткий, его ПОСЛЕДНЕЕ предложение содержит триггер
первого лица («Собираю REPORT.md сейчас.») и при этом это не вопрос и не обращение
к пользователю («скажи / скинь / если / когда»).
"""

from __future__ import annotations

import re
from typing import Iterable, Optional

try:
    from . import rules
except ImportError:  # flat import (tests, dev)
    import rules

MAX_CHARS = 400
_TAIL = 240
# Граница предложения — только когда после точки идёт заглавная/кавычка. Иначе «vs. именные»,
# «т.д. и прочее» или REPORT.md рвут последнее предложение и прячут глагол-триггер.
_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-ZА-ЯЁÀ-ÖØ-ÞΆ-Ϋ\"«„'(])|\n+")
_cache: dict[str, tuple] = {}


def last_sentence(text: str) -> str:
    parts = [p for p in _SPLIT_RE.split((text or "").strip()[-_TAIL:]) if p.strip()]
    return parts[-1].strip() if parts else ""


def _compiled(lang: str):
    if lang not in _cache:
        _cache[lang] = rules.build_pattern(lang)
    return _cache[lang]


def announces_action(
    text: str,
    languages: Optional[Iterable[str]] = None,
    max_chars: int = MAX_CHARS,
) -> bool:
    """True, если ответ — короткий анонс действия без вызова инструмента."""
    t = (text or "").strip()
    if not t or len(t) > max_chars:
        return False
    s = last_sentence(t)
    if not s or s.rstrip().endswith("?"):
        return False
    langs = list(languages) if languages else list(rules.DEFAULT_LANGUAGES)
    for lang in langs:
        trig, user = _compiled(lang)
        if trig is None:
            continue
        if user is not None and user.search(s):
            return False
        if trig.search(s):
            return True
    return False


def matched_language(text: str, languages: Optional[Iterable[str]] = None) -> Optional[str]:
    """Каким языком сработало (для лога/метрик), либо None."""
    s = last_sentence((text or "").strip()[-_TAIL:])
    for lang in (list(languages) if languages else list(rules.DEFAULT_LANGUAGES)):
        trig, user = _compiled(lang)
        if trig is None or not s:
            continue
        if user is not None and user.search(s):
            return None
        if trig.search(s):
            return lang
    return None
