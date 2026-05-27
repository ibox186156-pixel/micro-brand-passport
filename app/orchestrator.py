import asyncio
import json
from typing import Protocol

from openai import AsyncOpenAI
from pydantic import ValidationError

from app.config import Settings
from app.schemas import CountryCode, LlmNarrativeOutput, MarketInputPayload, PersonaNarrative

COUNTRY_CONTEXT: dict[CountryCode, str] = {
    "SG": "Premium quality, rapid delivery, tech-savvy professionals, strong retail trust signals.",
    "MY": "Halal assurance, family values, Bahasa Malaysia messaging, short-video discovery.",
    "ID": "Live commerce, community buying behavior, COD sensitivity, value-led bundles.",
}


class NarrativeProvider(Protocol):
    async def build_narrative(
        self,
        country: CountryCode,
        payload: MarketInputPayload,
    ) -> PersonaNarrative:
        """Build one localized market narrative."""


class DeterministicNarrativeProvider:
    """Local provider used for tests, demos, and development without API keys."""

    async def build_narrative(
        self,
        country: CountryCode,
        payload: MarketInputPayload,
    ) -> PersonaNarrative:
        await asyncio.sleep(0)
        context = COUNTRY_CONTEXT[country]
        selling_points = ", ".join(payload.selling_points[:3])
        return PersonaNarrative(
            country=country,
            localized_positioning=(
                f"Position {payload.brand_name} as a {payload.category} brand for {country} "
                f"buyers, emphasizing {selling_points} within local context: {context}"
            ),
            pdp_hero_copy=(
                f"{payload.brand_name} brings {selling_points} to everyday {country} shoppers "
                "with a clear promise, localized trust cues, and a low-friction first purchase."
            ),
            risk_warning=(
                "Validate claims, certifications, import rules, advertising compliance, and "
                "marketplace category restrictions before paid launch."
            ),
        )


class OpenAICompatibleNarrativeProvider:
    """Async provider for OpenAI-compatible chat completion APIs."""

    def __init__(self, settings: Settings) -> None:
        if settings.llm_api_key is None:
            raise ValueError("LLM_API_KEY is required when ENABLE_LLM=true.")

        self._settings = settings
        self._client = AsyncOpenAI(
            api_key=settings.llm_api_key.get_secret_value(),
            base_url=settings.llm_base_url,
            timeout=settings.llm_timeout_seconds,
        )

    async def build_narrative(
        self,
        country: CountryCode,
        payload: MarketInputPayload,
    ) -> PersonaNarrative:
        response = await self._client.chat.completions.create(
            model=self._settings.llm_model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a senior cross-border brand strategist. "
                        f"Country: {country}. Local context: {COUNTRY_CONTEXT[country]}. "
                        "Return only valid JSON with keys: localized_positioning, "
                        "pdp_hero_copy, risk_warning."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Brand: {payload.brand_name}\n"
                        f"Category: {payload.category}\n"
                        f"Selling points: {', '.join(payload.selling_points)}\n"
                        "Create concise executive-ready localization advice."
                    ),
                },
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
        )

        raw_text = response.choices[0].message.content or ""
        structured_output = self._parse_structured_output(raw_text)
        return PersonaNarrative(
            country=country,
            localized_positioning=structured_output.localized_positioning,
            pdp_hero_copy=structured_output.pdp_hero_copy,
            risk_warning=structured_output.risk_warning,
        )

    def _parse_structured_output(self, raw_text: str) -> LlmNarrativeOutput:
        try:
            return LlmNarrativeOutput.model_validate_json(raw_text)
        except ValidationError:
            parsed = json.loads(raw_text)
            return LlmNarrativeOutput.model_validate(parsed)


def build_narrative_provider(settings: Settings) -> NarrativeProvider:
    if settings.enable_llm:
        return OpenAICompatibleNarrativeProvider(settings)
    return DeterministicNarrativeProvider()


async def build_country_narratives(
    payload: MarketInputPayload,
    provider: NarrativeProvider,
) -> list[PersonaNarrative]:
    tasks = [provider.build_narrative(country, payload) for country in payload.target_countries]
    return await asyncio.gather(*tasks)
