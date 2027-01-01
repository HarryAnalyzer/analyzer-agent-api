"""Zero-dependency Python client and MCP stdio bridge for Analyzer Finance Agent API."""

from .client import (
    DEFAULT_BASE_URL,
    DEFAULT_NETWORK,
    SOLANA_NETWORK,
    AnalyzerAgentClient,
    AnalyzerApiError,
)

__version__ = "1.6.1"
__all__ = [
    "AnalyzerAgentClient",
    "AnalyzerApiError",
    "DEFAULT_BASE_URL",
    "DEFAULT_NETWORK",
    "SOLANA_NETWORK",
    "__version__",
]
