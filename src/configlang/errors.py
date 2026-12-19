"""Domain-specific errors with readable source locations."""


class ConfigLanguageError(Exception):
    """Base class for configuration language errors."""


class ConfigSyntaxError(ConfigLanguageError):
    """Raised when input does not match the language grammar."""


class ConfigSemanticError(ConfigLanguageError):
    """Raised when a syntactically valid program is semantically invalid."""
