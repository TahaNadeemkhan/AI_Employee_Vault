"""Shared Pydantic types for LLM provider interface."""
from pydantic import BaseModel, Field


class LLMRequest(BaseModel):
    """Request to LLM provider."""
    prompt: str = Field(min_length=1, max_length=100000)
    max_tokens: int = Field(default=1000, ge=1, le=4096)
    temperature: float = Field(default=0.7, ge=0.0, le=1.0)
    system_prompt: str | None = Field(default=None, max_length=10000)

    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "Generate action plan for task",
                "max_tokens": 500,
                "temperature": 0.7
            }
        }


class LLMResponse(BaseModel):
    """Response from LLM provider."""
    text: str
    provider: str  # e.g., "claude", "gemini"
    model: str  # e.g., "claude-sonnet-4-5"
    tokens_used: int = Field(ge=0)
    finish_reason: str | None = None  # "end_turn", "max_tokens", "stop_sequence"

    class Config:
        json_schema_extra = {
            "example": {
                "text": "Here is the generated action plan...",
                "provider": "claude",
                "model": "claude-sonnet-4-5",
                "tokens_used": 450
            }
        }
