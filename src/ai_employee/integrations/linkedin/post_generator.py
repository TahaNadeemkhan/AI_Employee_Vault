"""LinkedIn Post Generator with Business Goals Alignment.

Generates LinkedIn posts aligned with business goals and calculates alignment scores.

Phase: GREEN (Silver Tier Phase 3)
"""

import logging
from typing import List, Dict, Optional
from pathlib import Path
from dataclasses import dataclass

from ai_employee.utils.business_goals import (
    BusinessGoals,
    BusinessGoalsParser,
    calculate_alignment_score
)

logger = logging.getLogger(__name__)


@dataclass
class PostVariation:
    """A LinkedIn post variation with alignment score."""

    content: str
    variation_name: str
    alignment_score: int
    score_breakdown: Dict[str, bool]

    def __post_init__(self):
        """Validate post variation."""
        if not self.content:
            raise ValueError("Post content cannot be empty")
        if self.alignment_score < 0 or self.alignment_score > 100:
            raise ValueError(f"Alignment score must be 0-100, got {self.alignment_score}")


class LinkedInPostGenerator:
    """Generates LinkedIn posts aligned with business goals."""

    def __init__(self, vault_path: Path):
        """
        Initialize post generator.

        Args:
            vault_path: Path to Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.parser = BusinessGoalsParser(vault_path=vault_path)
        self.goals: Optional[BusinessGoals] = None

    def load_goals(self) -> BusinessGoals:
        """
        Load business goals from Business_Goals.md.

        Returns:
            BusinessGoals model with parsed data
        """
        self.goals = self.parser.parse()
        logger.info(
            f"Loaded business goals: ${self.goals.current_mtd:,} / "
            f"${self.goals.revenue_target:,} ({self.goals.progress_percentage()}%)"
        )
        return self.goals

    def generate_variations(
        self,
        accomplishment: str,
        num_variations: int = 3
    ) -> List[PostVariation]:
        """
        Generate multiple post variations from an accomplishment.

        Args:
            accomplishment: Business accomplishment to post about
            num_variations: Number of variations to generate (default 3)

        Returns:
            List of PostVariation objects with content and scores
        """
        if not self.goals:
            self.load_goals()

        variations = []

        # Variation 1: Professional - High alignment
        professional = self._generate_professional_post(accomplishment)
        variations.append(self._create_variation(
            content=professional,
            name="Professional"
        ))

        # Variation 2: Casual - Medium-high alignment
        if num_variations >= 2:
            casual = self._generate_casual_post(accomplishment)
            variations.append(self._create_variation(
                content=casual,
                name="Casual"
            ))

        # Variation 3: Technical - Medium-high alignment
        if num_variations >= 3:
            technical = self._generate_technical_post(accomplishment)
            variations.append(self._create_variation(
                content=technical,
                name="Technical"
            ))

        # Sort by alignment score (highest first)
        variations.sort(key=lambda x: x.alignment_score, reverse=True)

        logger.info(
            f"Generated {len(variations)} variations with scores: "
            f"{[v.alignment_score for v in variations]}"
        )

        return variations

    def _create_variation(self, content: str, name: str) -> PostVariation:
        """Create a PostVariation with calculated alignment score."""
        score = calculate_alignment_score(content, self.goals)

        # Calculate score breakdown
        breakdown = self._calculate_breakdown(content)

        return PostVariation(
            content=content,
            variation_name=name,
            alignment_score=score,
            score_breakdown=breakdown
        )

    def _calculate_breakdown(self, post_text: str) -> Dict[str, bool]:
        """
        Calculate which components contributed to the alignment score.

        Returns:
            Dict with revenue_mention, objectives_mention, strategic_keywords
        """
        post_lower = post_text.lower()

        # Check revenue mention
        revenue_keywords = [
            'revenue', 'money', 'profit', 'earnings', 'income',
            '$', 'dollars', 'sales', 'target', 'goal', 'achieved'
        ]
        has_revenue = any(keyword in post_lower for keyword in revenue_keywords)

        # Check objectives mention
        has_objectives = False
        if self.goals and self.goals.objectives:
            for objective in self.goals.objectives:
                import re
                objective_words = re.findall(r'\b\w{4,}\b', objective.lower())
                if any(word in post_lower for word in objective_words):
                    has_objectives = True
                    break

        # Check strategic keywords
        strategic_keywords = [
            'automation', 'ai', 'efficiency', 'growth', 'client',
            'innovation', 'scale', 'optimize', 'strategy', 'vision'
        ]
        has_strategic = any(keyword in post_lower for keyword in strategic_keywords)

        return {
            'revenue_mention': has_revenue,
            'objectives_mention': has_objectives,
            'strategic_keywords': has_strategic
        }

    def _generate_professional_post(self, accomplishment: str) -> str:
        """
        Generate professional-toned post with maximum alignment.

        Format:
        - Revenue progress mention
        - Accomplishment details
        - Strategic objective alignment
        - Engagement question
        - Hashtags
        """
        lines = []

        # Revenue progress (if available)
        if self.goals and self.goals.revenue_target > 0:
            progress = self.goals.progress_percentage()
            lines.append(
                f"Excited to share we've hit ${self.goals.current_mtd:,} "
                f"toward our ${self.goals.revenue_target:,} Q1 goal! 🎯"
            )
            lines.append("")

        # Accomplishment
        lines.append(accomplishment)
        lines.append("")

        # Strategic alignment (if objectives available)
        if self.goals and self.goals.objectives:
            first_objective = self.goals.objectives[0]
            lines.append(
                f"This aligns perfectly with our mission to {first_objective.lower()}."
            )
            lines.append("")

        # Engagement question
        lines.append("What's your biggest business challenge right now? Let's discuss! 💡")
        lines.append("")

        # Hashtags
        lines.append("#BusinessGrowth #AI #Automation #Efficiency #Innovation")

        return "\n".join(lines)

    def _generate_casual_post(self, accomplishment: str) -> str:
        """
        Generate casual-toned post with good alignment.

        Format:
        - Casual hook
        - Accomplishment
        - Revenue mention (if available)
        - Light strategic keywords
        - Hashtags
        """
        lines = []

        # Casual hook
        lines.append("Here's something cool we just pulled off 🎉")
        lines.append("")

        # Accomplishment
        lines.append(accomplishment)
        lines.append("")

        # Revenue mention (if available)
        if self.goals and self.goals.revenue_target > 0:
            progress = self.goals.progress_percentage()
            lines.append(
                f"This brings us to {progress:.0f}% of our Q1 revenue target. "
                f"Not bad for a Tuesday! 😄"
            )
            lines.append("")

        # Strategic keywords
        lines.append(
            "Turns out, people want AI-powered efficiency. Who knew? 🤖"
        )
        lines.append("")

        # Engagement
        lines.append("What wins are you celebrating this week?")
        lines.append("")

        # Hashtags
        lines.append("#StartupLife #AI #Growth #SmallWins")

        return "\n".join(lines)

    def _generate_technical_post(self, accomplishment: str) -> str:
        """
        Generate technical-toned post with strategic keywords.

        Format:
        - Technical accomplishment
        - Revenue impact (if available)
        - Strategic tech keywords
        - Tech stack details
        - Hashtags
        """
        lines = []

        # Technical accomplishment
        lines.append(accomplishment)
        lines.append("")

        # Revenue impact
        if self.goals and self.goals.revenue_target > 0:
            lines.append(
                f"Impact: ${self.goals.current_mtd:,} ARR toward "
                f"${self.goals.revenue_target:,} Q1 target."
            )
            lines.append("")

        # Strategic tech keywords
        lines.append(
            "Tech: AI automation (Claude API + Python FastAPI) "
            "enabling 10x efficiency gains."
        )
        lines.append("")

        # Strategic objective
        if self.goals and self.goals.objectives:
            lines.append(f"This is how we scale: {self.goals.objectives[0].lower()}.")
            lines.append("")

        # Engagement
        lines.append("What's your favorite AI integration right now?")
        lines.append("")

        # Hashtags
        lines.append("#AI #TechStack #Automation #APIIntegration")

        return "\n".join(lines)

    def format_approval_request(
        self,
        variations: List[PostVariation],
        request_title: str = "LinkedIn Post Approval"
    ) -> str:
        """
        Format variations into HITL approval request.

        Args:
            variations: List of post variations
            request_title: Title for approval request

        Returns:
            Formatted markdown with YAML frontmatter
        """
        lines = []

        # YAML frontmatter
        lines.append("---")
        lines.append("type: linkedin_approval")
        lines.append("alignment_scores:")
        for i, var in enumerate(variations, 1):
            lines.append(f"  variation_{i}: {var.alignment_score}")
        lines.append("business_goals:")
        if self.goals:
            lines.append(f"  revenue_target: {self.goals.revenue_target}")
            lines.append(f"  current_mtd: {self.goals.current_mtd}")
            lines.append(f"  progress_percentage: {self.goals.progress_percentage()}")
        lines.append("---")
        lines.append("")

        # Title
        lines.append(f"# {request_title}")
        lines.append("")

        # Variations
        for i, var in enumerate(variations, 1):
            lines.append(f"## Variation {i}: {var.variation_name} (Score: {var.alignment_score}/100)")
            lines.append("")

            # Score breakdown
            lines.append("**Why this score:**")
            lines.append(
                f"- Revenue mention: {'Yes' if var.score_breakdown['revenue_mention'] else 'No'} "
                f"({'+ 40 pts' if var.score_breakdown['revenue_mention'] else '0 pts'})"
            )
            lines.append(
                f"- Objectives mention: {'Yes' if var.score_breakdown['objectives_mention'] else 'No'} "
                f"({'+ 30 pts' if var.score_breakdown['objectives_mention'] else '0 pts'})"
            )
            lines.append(
                f"- Strategic keywords: {'Yes' if var.score_breakdown['strategic_keywords'] else 'No'} "
                f"({'+ 30 pts' if var.score_breakdown['strategic_keywords'] else '0 pts'})"
            )
            lines.append("")

            # Post content
            lines.append("**Post:**")
            lines.append("```")
            lines.append(var.content)
            lines.append("```")
            lines.append("")

        # Recommendation
        best_score = max(v.alignment_score for v in variations)
        best_variations = [v for v in variations if v.alignment_score == best_score]

        lines.append("## Recommendation")
        lines.append("")
        if len(best_variations) == 1:
            lines.append(
                f"**Variation {variations.index(best_variations[0]) + 1}** "
                f"({best_variations[0].variation_name}) has the highest alignment "
                f"score ({best_score}/100) and best supports business goals."
            )
        else:
            var_names = ", ".join(v.variation_name for v in best_variations)
            lines.append(
                f"Multiple variations tied at {best_score}/100: {var_names}. "
                f"Choose based on preferred tone."
            )

        return "\n".join(lines)
