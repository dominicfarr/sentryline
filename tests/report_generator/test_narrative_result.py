"""NarrativeResult: the success/failure shape crossing the Narrative seam."""

from sentryline.report_generator.narrative_generator import NarrativeResult


def test_given_narrative_text_when_result_is_built_then_it_succeeded():
    """Given drafted text, when a result is built, then it is a success."""
    result = NarrativeResult(text="A backpack was left unattended.")

    assert result.succeeded is True
    assert result.text == "A backpack was left unattended."
    assert result.error is None


def test_given_an_error_when_result_is_built_then_it_did_not_succeed():
    """Given an Ollama failure, when a result is built, then it has no text."""
    result = NarrativeResult(text=None, error="Ollama timed out")

    assert result.succeeded is False
    assert result.text is None
    assert result.error == "Ollama timed out"
