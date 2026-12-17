class RemixLabError(Exception):
    """Base error for all expected, user-facing failures."""


class AudioLoadError(RemixLabError):
    """The audio file is missing, unreadable, or unusable for analysis."""


class AnalysisError(RemixLabError):
    """The audio was loaded but could not be analyzed (e.g. silence)."""


class KeyParseError(RemixLabError, ValueError):
    """A key string such as 'Am' or '8A' could not be parsed."""
