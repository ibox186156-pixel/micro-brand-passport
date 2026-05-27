from app.config import Settings
from app.orchestrator import OpenAICompatibleNarrativeProvider


def test_openai_compatible_provider_parses_structured_output() -> None:
    provider = object.__new__(OpenAICompatibleNarrativeProvider)
    output = provider._parse_structured_output(
        """
        {
          "localized_positioning": "Position the product around premium local routines.",
          "pdp_hero_copy": "A concise PDP hero message with concrete buyer value.",
          "risk_warning": "Validate import, certification, and advertising claims before launch."
        }
        """
    )

    assert output.localized_positioning.startswith("Position")


def test_llm_settings_require_api_key() -> None:
    settings = Settings(enable_llm=True, llm_api_key=None)

    try:
        OpenAICompatibleNarrativeProvider(settings)
    except ValueError as exc:
        assert "LLM_API_KEY" in str(exc)
    else:
        raise AssertionError("Expected missing API key to fail.")
