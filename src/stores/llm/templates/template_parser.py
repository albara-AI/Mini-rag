"""Loads prompt templates per language from src/stores/llm/templates/locales/<language>/<group>.py."""
import importlib
import os
from string import Template

LOCALES_PACKAGE = "src.stores.llm.templates.locales"


class TemplateParser:
    """
    Purpose: Give prompts in the chosen language, falling back to the default language.
    """

    def __init__(self, language: str | None = None, default_language: str = "en") -> None:
        """
        Purpose: Remember where the locales live and pick the starting language.
        Args:
            language: wanted language folder name, e.g. "ar"; None or unknown means default_language.
            default_language: language used when the wanted one has no folder.
        """
        self.locales_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "locales")
        self.default_language = default_language
        self.language = default_language
        self.set_language(language)

    def has_language(self, language: str | None) -> bool:
        """
        Purpose: Check that a language has a locales folder.
        Args:
            language: language folder name.
        Returns:
            True only for a plain identifier (so no path traversal) with an existing folder.
        """
        if not language or not language.isidentifier():
            return False
        return os.path.isdir(os.path.join(self.locales_dir, language))

    def set_language(self, language: str | None) -> None:
        """
        Purpose: Switch the current language.
        Args:
            language: wanted language; an unknown one falls back to default_language.
        """
        self.language = language if language and self.has_language(language) else self.default_language

    def get(self, group: str, key: str, variables: dict | None = None) -> str | None:
        """
        Purpose: Read one template and fill its $placeholders.
        Args:
            group: template file name without .py, e.g. "rag".
            key: Template variable inside that file, e.g. "system_prompt".
            variables: values for the template's $placeholders.
        Returns:
            The filled text, or None if the group file or the key does not exist.
        Raises:
            KeyError: if the template needs a variable that was not given.
        """
        if not group or not key or not group.isidentifier():
            return None

        try:
            module = importlib.import_module(f"{LOCALES_PACKAGE}.{self.language}.{group}")
        except ModuleNotFoundError:
            return None

        template = getattr(module, key, None)
        if not isinstance(template, Template):
            return None
        return template.substitute(variables or {})
