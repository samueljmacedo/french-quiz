import pytest

from app.grading import grade, normalize


def test_normalize_strips_accents_case_and_article():
    assert normalize("  O Pão! ") == "pao"


@pytest.mark.parametrize("answer", ["obrigado", "Obrigada", "obrigado."])
def test_accepts_alternatives(answer):
    assert grade(answer, "obrigado; obrigada").correct


def test_tolerates_small_transcription_errors():
    result = grade("amanha", "amanhã")
    assert result.correct and result.quality == 5
    assert grade("talves", "talvez").correct


def test_wrong_and_empty_answers():
    assert not grade("cachorro", "gato").correct
    empty = grade("", "gato")
    assert not empty.correct and empty.quality == 0
