"""Zero-dependency Python client and MCP stdio bridge for Analyzer Finance Agent API."""

from .client import (
    DEFAULT_BASE_URL,
    DEFAULT_NETWORK,
    AnalyzerAgentClient,
    AnalyzerApiError,
)

__version__ = "1.2.0"
__all__ = [
    "AnalyzerAgentClient",
    "AnalyzerApiError",
    "DEFAULT_BASE_URL",
    "DEFAULT_NETWORK",
    "__version__",
]
