"""Parser and translator for the ConfigLang educational language."""

from configlang.errors import ConfigLanguageError
from configlang.parser import parse_source

__all__ = ["ConfigLanguageError", "parse_source"]
