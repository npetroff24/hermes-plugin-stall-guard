"""Детектор: реальные строки из сессий + многоязычный смоук."""

import pytest

import samples
from detect import announces_action, last_sentence, matched_language


@pytest.mark.parametrize("text", samples.RU_STALL)
def test_russian_announcement_detected(text):
    assert announces_action(text) is True
    assert matched_language(text) == "ru"


@pytest.mark.parametrize("text", samples.RU_ANSWER)
def test_russian_answers_ignored(text):
    assert announces_action(text) is False


@pytest.mark.parametrize("lang", sorted(samples.OTHER))
def test_other_language_smoke(lang):
    stalls, answers = samples.OTHER[lang]
    for text in stalls:
        assert announces_action(text, [lang]) is True, f"{lang}: не поймал {text!r}"
    for text in answers:
        assert announces_action(text, [lang]) is False, f"{lang}: ложное {text!r}"


def test_disabled_language_is_not_used():
    text = "Los tiempos están cerrados. Escribo REPORT.md ahora."
    assert announces_action(text, ["ru", "en"]) is False
    assert announces_action(text, ["es"]) is True


def test_last_sentence_survives_dotted_filename():
    text = "All timings are closed. I will now write REPORT.md."
    assert last_sentence(text).endswith("REPORT.md.")
    assert announces_action(text, ["en"]) is True


def test_dotted_filename_does_not_break_russian():
    assert announces_action("Тайминги закрыты. Собираю REPORT.md сейчас.", ["ru"]) is True


def test_question_and_user_directed_are_not_announcements():
    assert announces_action("Начинаю писать T09?", ["ru"]) is False
    assert announces_action("Пишу T09, если скажешь.", ["ru"]) is False


def test_long_text_is_not_an_announcement():
    long_text = "Пишу T09. " * 60
    assert announces_action(long_text, ["ru"]) is False


def test_empty_and_junk():
    for junk in ("", None, "   ", "ок", "42", "REPORT.md"):
        assert announces_action(junk, ["ru", "en"]) is False
