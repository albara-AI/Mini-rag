"""Builds the right LLM provider (OpenAI or Cohere) from the app settings."""
from typing import Any

from app.helpers.Config import Settings

from .LLMEnums import LLMEnums
from .LLMInterface import LLMInterface
from .providers import CoHereProvider, OpenAIProvider


class LLMProviderFactory:
    """
    Purpose: Single place that knows how to create each provider, so the rest of the app only asks for a name.
    """

    def __init__(self, config: Settings) -> None:
        """
        Purpose: Keep the settings used to build providers.
        Args:
            config: app settings (API keys and default generation values).
        """
        self.config = config

    def _shared_defaults(self) -> dict[str, Any]:
        """
        Purpose: Collect the default generation values set in .env, skipping unset ones.
        Returns:
            Keyword arguments for a provider; unset (None) values are left out so the provider keeps its own defaults.
        """
        defaults = {
            "default_input_max_characters": self.config.DEFAULT_INPUT_MAX_CHARACTERS,
            "default_generation_max_output_tokens": self.config.DEFAULT_GENERATION_MAX_OUTPUT_TOKENS,
            "default_generation_temperature": self.config.DEFAULT_GENERATION_TEMPERATURE,
        }
        return {key: value for key, value in defaults.items() if value is not None}

    def create(self, provider: str) -> LLMInterface | None:
        """
        Purpose: Create the provider whose name matches an LLMEnums value.
        Args:
            provider: provider name from settings, e.g. "OPENAI" or "COHERE".
        Returns:
            A ready provider, or None if the name is not a known provider.
        """
        if provider == LLMEnums.OPENAI.value:
            return OpenAIProvider(
                api_key=self.config.OPENAI_API_KEY,
                api_url=self.config.OPENAI_API_URL,
                **self._shared_defaults(),
            )

        if provider == LLMEnums.COHERE.value:
            return CoHereProvider(
                api_key=self.config.COHERE_API_KEY,
                **self._shared_defaults(),
            )

        return None
