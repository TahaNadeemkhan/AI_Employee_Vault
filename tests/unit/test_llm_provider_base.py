"""Unit tests for LLMProvider abstract base class."""
import pytest
from src.shared.providers.base import LLMProvider
from src.shared.providers.types import LLMRequest, LLMResponse


def test_llm_provider_cannot_instantiate_abstract_class():
    """Verify LLMProvider ABC cannot be instantiated directly."""
    with pytest.raises(TypeError, match="Can't instantiate abstract class"):
        LLMProvider()


def test_llm_provider_enforce_generate_method():
    """Verify subclass must implement generate method."""
    class IncompleteProvider(LLMProvider):
        async def health_check(self) -> bool:
            return True

    with pytest.raises(TypeError, match="Can't instantiate abstract class"):
        IncompleteProvider()


def test_llm_provider_enforce_health_check_method():
    """Verify subclass must implement health_check method."""
    class IncompleteProvider(LLMProvider):
        async def generate(self, request: LLMRequest) -> LLMResponse:
            pass

    with pytest.raises(TypeError, match="Can't instantiate abstract class"):
        IncompleteProvider()
