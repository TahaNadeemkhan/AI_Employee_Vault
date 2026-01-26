"""
LinkedIn Integration - Auto-generate and post LinkedIn content
"""

from ai_employee.integrations.linkedin.linkedin_poster import (
    LinkedInPoster,
    LinkedInConfig,
    LinkedInAPIClient,
)

from ai_employee.integrations.linkedin.post_generator import (
    LinkedInPostGenerator,
    PostVariation,
)

__all__ = [
    "LinkedInPoster",
    "LinkedInConfig",
    "LinkedInAPIClient",
    "LinkedInPostGenerator",
    "PostVariation",
]
