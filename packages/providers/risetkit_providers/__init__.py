"""LLM provider adapters with a stable interface.

All provider-specific HTTP/JSON handling stays inside adapters. API keys are
constructor inputs only and are never returned or logged.
"""

from risetkit_providers.demo import DemoProvider
from risetkit_providers.testing import FakeProvider

__all__ = ["DemoProvider", "FakeProvider"]
