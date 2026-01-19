"""Abstract base class for LLM providers."""
from abc import ABC, abstractmethod
from src.shared.providers.types import LLMRequest, LLMResponse


class LLMProvider(ABC):
    """
    Abstract base class for LLM providers.

    All LLM providers (Claude, Gemini, Qwen, GPT) must implement this interface
    to enable hot-swapping via PRIMARY_LLM_PROVIDER environment variable.
    """

    @abstractmethod
    async def generate(self, request: LLMRequest) -> LLMResponse:
        """
        Generate text completion from prompt.

        Args:
            request: LLM request with prompt, max_tokens, temperature

        Returns:
            LLM response with generated text, provider info, token usage

        Raises:
            ProviderError: If provider API fails
            RateLimitError: If rate limit exceeded (429)
        """
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """
        Check if provider API is available.

        Returns:
            True if provider is healthy, False otherwise
        """
        pass
