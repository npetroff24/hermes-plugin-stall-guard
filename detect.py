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


_CLAUSE_SPLIT_RE = re.compile(
    r"[;\u2014\u2013]\s*|\s+:\s+|:\s+|\s*,\s+(?=(?:y|ahora|luego|entonces|así que|asi que)\b)",
    re.IGNORECASE,
)


def _clauses(sentence: str) -> list:
    """Trailing clauses of the last sentence (split on ; — – : and connector commas)."""
    parts = [c.strip() for c in _CLAUSE_SPLIT_RE.split(sentence or "") if c and c.strip()]
    return parts or ([sentence.strip()] if sentence and sentence.strip() else [])


def announces_action(
    text: str,
    languages: Optional[Iterable[str]] = None,
    max_chars: int = MAX_CHARS,
) -> bool:
    """True, если ответ — короткий анонс действия без вызова инструмента.

    The trigger search and the user-directed veto run per trailing clause
    (split on ; — – : and comma+connector), so a narration after a colon/dash
    still fires, while a user-directed word in an earlier clause does not veto
    a narration in the final clause. The veto still blocks its own clause.
    """
    t = (text or "").strip()
    if not t or len(t) > max_chars:
        return False
    s = last_sentence(t)
    if not s or s.rstrip().endswith("?"):
        return False
    langs = list(languages) if languages else list(rules.DEFAULT_LANGUAGES)
    # Whole-sentence veto (upstream semantics): a user-directed phrase anywhere in
    # the last sentence kills the announcement ("Скажи слово — поставлю ...").
    # The clause walk only relaxes WHERE the trigger may sit, so narrations after
    # a colon/dash ("Sigo con X: publico ...") still fire.
    for lang in langs:
        _trig, user = _compiled(lang)
        if user is not None and user.search(s):
            return False
    for clause in _clauses(s):
        if clause.rstrip().endswith("?"):
            continue
        for lang in langs:
            trig, _user = _compiled(lang)
            if trig is not None and trig.search(clause):
                return True
    return False


def matched_language(text: str, languages: Optional[Iterable[str]] = None) -> Optional[str]:
    """Каким языком сработало (для лога/метрик), либо None."""
    s = last_sentence((text or "").strip()[-_TAIL:])
    langs = list(languages) if languages else list(rules.DEFAULT_LANGUAGES)
    for lang in langs:
        _trig, user = _compiled(lang)
        if user is not None and user.search(s):
            return None
    for clause in _clauses(s):
        for lang in langs:
            trig, _user = _compiled(lang)
            if trig is not None and trig.search(clause):
                return lang
    return None
