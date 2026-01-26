"""Business Goals Parser for LinkedIn alignment.

Parses Business_Goals.md to extract revenue targets and strategic objectives
for aligning LinkedIn posts with business goals.
"""

import re
import logging
from pathlib import Path
from typing import List, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class BusinessGoals(BaseModel):
    """Business goals data model with revenue and objectives."""

    revenue_target: int = Field(default=0, description="Q1 revenue target in dollars")
    current_mtd: int = Field(default=0, description="Current month-to-date revenue")
    remaining: int = Field(default=0, description="Remaining revenue to target")
    objectives: List[str] = Field(default_factory=list, description="Strategic objectives")

    def progress_percentage(self) -> float:
        """Calculate progress percentage toward target."""
        if self.revenue_target == 0:
            return 0.0
        return round((self.current_mtd / self.revenue_target) * 100, 1)

    def update_remaining(self):
        """Update remaining amount based on target and current."""
        self.remaining = max(0, self.revenue_target - self.current_mtd)


class BusinessGoalsParser:
    """Parser for Business_Goals.md file."""

    def __init__(self, vault_path: Path):
        """
        Initialize parser with vault path.

        Args:
            vault_path: Path to Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.goals_file = self.vault_path / "Business_Goals.md"

    def parse(self) -> BusinessGoals:
        """
        Parse Business_Goals.md and extract revenue targets and objectives.

        Returns:
            BusinessGoals model with parsed data, or defaults if file missing
        """
        if not self.goals_file.exists():
            logger.warning(f"Business_Goals.md not found at {self.goals_file}")
            return BusinessGoals()

        try:
            content = self.goals_file.read_text(encoding='utf-8')

            revenue_target = self._extract_revenue_target(content)
            current_mtd = self._extract_current_mtd(content)
            objectives = self._extract_objectives(content)

            goals = BusinessGoals(
                revenue_target=revenue_target,
                current_mtd=current_mtd,
                objectives=objectives
            )
            goals.update_remaining()

            logger.info(
                f"Parsed business goals: ${current_mtd:,} / ${revenue_target:,} "
                f"({goals.progress_percentage()}%)"
            )

            return goals

        except Exception as e:
            logger.error(f"Failed to parse Business_Goals.md: {e}")
            return BusinessGoals()

    def _extract_revenue_target(self, content: str) -> int:
        """Extract Q1 revenue target from content."""
        # Match patterns like: "Q1 Target: $10,000" or "**Q1 Target**: $10,000"
        patterns = [
            r'Q1\s+Target[:\s]+\$?([\d,]+(?:\.\d{2})?)',
            r'\*\*Q1\s+Target\*\*[:\s]+\$?([\d,]+(?:\.\d{2})?)',
            r'Revenue\s+Target[:\s]+\$?([\d,]+(?:\.\d{2})?)',
        ]

        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                try:
                    value_str = match.group(1).replace(',', '').replace('.00', '')
                    return int(float(value_str))
                except (ValueError, AttributeError):
                    continue

        return 0

    def _extract_current_mtd(self, content: str) -> int:
        """Extract current month-to-date revenue from content."""
        patterns = [
            r'Current\s+MTD[:\s]+\$?([\d,]+(?:\.\d{2})?)',
            r'\*\*Current\s+MTD\*\*[:\s]+\$?([\d,]+(?:\.\d{2})?)',
            r'Month[- ]to[- ]Date[:\s]+\$?([\d,]+(?:\.\d{2})?)',
        ]

        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                try:
                    value_str = match.group(1).replace(',', '').replace('.00', '')
                    return int(float(value_str))
                except (ValueError, AttributeError):
                    continue

        return 0

    def _extract_objectives(self, content: str) -> List[str]:
        """Extract strategic objectives from content."""
        objectives = []

        # Find "Strategic Objectives" or "Strategic Focus" section
        # Match section header and capture until next ## header or end
        patterns = [
            r'##\s+Strategic\s+Objectives\s*\n(.*?)(?=\n##|\Z)',
            r'##\s+Strategic\s+Focus\s*\n(.*?)(?=\n##|\Z)',
        ]

        for pattern in patterns:
            match = re.search(pattern, content, re.MULTILINE | re.IGNORECASE | re.DOTALL)
            if match:
                section_text = match.group(1)

                # Extract top-level bullet points only (not nested)
                lines = section_text.strip().split('\n')
                for line in lines:
                    # Match lines starting with "- " (not "  - " or "\t- " for nested)
                    # Use negative lookbehind to ensure no leading whitespace
                    if re.match(r'^-\s+(.+)$', line) and not line.startswith((' ', '\t')):
                        objective = re.sub(r'^-\s+', '', line).strip()
                        objectives.append(objective)

                break  # Found objectives, stop searching

        return objectives


def calculate_alignment_score(post_text: str, goals: BusinessGoals) -> int:
    """
    Calculate how well a post aligns with business goals.

    Scoring:
    - +40 points: Mentions revenue/money/financial progress
    - +30 points: Mentions strategic objectives
    - +30 points: Mentions strategic focus keywords

    Args:
        post_text: LinkedIn post text to analyze
        goals: BusinessGoals model with targets and objectives

    Returns:
        Alignment score (0-100)
    """
    score = 0
    post_lower = post_text.lower()

    # Check for revenue mention (+40 points)
    revenue_keywords = [
        'revenue', 'money', 'profit', 'earnings', 'income',
        '$', 'dollars', 'sales', 'target', 'goal', 'achieved'
    ]
    if any(keyword in post_lower for keyword in revenue_keywords):
        score += 40
        logger.debug("Post mentions revenue (+40 points)")

    # Check for objectives mention (+30 points)
    if goals.objectives:
        objectives_mentioned = 0
        for objective in goals.objectives:
            # Check if any significant words from objective are in post
            objective_words = re.findall(r'\b\w{4,}\b', objective.lower())
            if any(word in post_lower for word in objective_words):
                objectives_mentioned += 1

        if objectives_mentioned > 0:
            score += 30
            logger.debug(f"Post mentions {objectives_mentioned} objectives (+30 points)")

    # Check for strategic focus keywords (+30 points)
    strategic_keywords = [
        'automation', 'automate', 'automated', 'automating',
        'ai', 'artificial intelligence',
        'efficiency', 'efficient', 'efficiently',
        'growth', 'grow', 'growing',
        'client', 'clients',
        'innovation', 'innovative', 'innovate',
        'scale', 'scaling', 'scalable',
        'optimize', 'optimization', 'optimized',
        'strategy', 'strategic',
        'vision', 'visionary'
    ]
    if any(keyword in post_lower for keyword in strategic_keywords):
        score += 30
        logger.debug("Post mentions strategic focus (+30 points)")

    logger.info(f"Alignment score: {score}/100")
    return min(score, 100)  # Cap at 100
