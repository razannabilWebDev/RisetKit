"""Research source adapters (OpenAlex, Crossref).

Source-specific HTTP/JSON handling stays here. Adapters never touch the
database, UI, or project permissions.
"""

from risetkit_sources.base import SearchPage, SourceAdapter, SourceError

__all__ = ["SearchPage", "SourceAdapter", "SourceError"]
