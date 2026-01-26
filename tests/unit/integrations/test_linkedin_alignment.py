"""Unit tests for LinkedIn post alignment scoring.

Tests the calculate_alignment_score function that measures how well
a LinkedIn post aligns with business goals.
"""

import pytest
from ai_employee.utils.business_goals import calculate_alignment_score, BusinessGoals


class TestAlignmentScoreWithRevenueMatch:
    """Tests for alignment scoring when post mentions revenue."""

    def test_calculate_alignment_score_with_revenue_mention(self):
        """Test scoring when post mentions revenue progress."""
        goals = BusinessGoals(
            revenue_target=10000,
            current_mtd=4500,
            objectives=["Increase automation", "Acquire clients"]
        )

        post_text = """
Excited to share we've hit $4,500 this month toward our $10,000 Q1 goal!
Our AI automation services are helping businesses save 20+ hours/week.
        """

        score = calculate_alignment_score(post_text, goals)

        # Should get points for revenue mention
        assert score >= 40
        assert score <= 100

    def test_score_with_revenue_keywords(self):
        """Test various revenue-related keywords."""
        goals = BusinessGoals()

        test_cases = [
            ("We achieved our revenue target!", 40),
            ("Profit margins improved 20%", 40),
            ("Sales are up this quarter", 40),
            ("Hit our earnings goal", 40),
        ]

        for post_text, expected_min_score in test_cases:
            score = calculate_alignment_score(post_text, goals)
            assert score >= expected_min_score


class TestAlignmentScoreWithObjectives:
    """Tests for alignment scoring with strategic objectives."""

    def test_score_with_objectives_mention(self):
        """Test scoring when post mentions strategic objectives."""
        goals = BusinessGoals(
            objectives=[
                "Launch new AI automation service",
                "Acquire 5 enterprise clients"
            ]
        )

        post_text = """
Just launched our new AI automation service!
Helping businesses automate repetitive tasks and save time.
        """

        score = calculate_alignment_score(post_text, goals)

        # Should get points for objectives mention
        assert score >= 30

    def test_score_with_multiple_objectives(self):
        """Test scoring when post mentions multiple objectives."""
        goals = BusinessGoals(
            objectives=[
                "AI automation",
                "Enterprise clients",
                "Personal branding"
            ]
        )

        post_text = """
Our AI automation platform now serves 3 enterprise clients!
Building in public and sharing our journey.
        """

        score = calculate_alignment_score(post_text, goals)

        # Should get objectives points
        assert score >= 30


class TestAlignmentScoreWithStrategicFocus:
    """Tests for alignment scoring with strategic focus keywords."""

    def test_score_with_strategic_keywords(self):
        """Test scoring when post uses strategic focus keywords."""
        goals = BusinessGoals()

        post_text = """
Leveraging AI to optimize our client workflows.
Automation is the key to scaling efficiently.
        """

        score = calculate_alignment_score(post_text, goals)

        # Should get points for strategic keywords
        assert score >= 30

    def test_strategic_keywords_list(self):
        """Test various strategic keywords."""
        goals = BusinessGoals()

        strategic_posts = [
            "Using AI to transform our business",
            "Automation drives efficiency",
            "Scaling our operations",
            "Innovation in client service",
        ]

        for post_text in strategic_posts:
            score = calculate_alignment_score(post_text, goals)
            assert score >= 30


class TestAlignmentScoreWithoutGoals:
    """Tests for alignment scoring when goals are missing."""

    def test_calculate_alignment_score_without_goals(self):
        """Test scoring with empty/default goals."""
        goals = BusinessGoals()  # All defaults (0, 0, [])

        post_text = "Just sharing some random thoughts about technology."

        score = calculate_alignment_score(post_text, goals)

        # Should return 0 when no keywords match
        assert score == 0

    def test_score_with_empty_objectives(self):
        """Test scoring when objectives list is empty."""
        goals = BusinessGoals(
            revenue_target=10000,
            current_mtd=5000,
            objectives=[]  # Empty
        )

        post_text = "Random post without revenue mention"

        score = calculate_alignment_score(post_text, goals)

        # Should not crash, should return valid score
        assert 0 <= score <= 100


class TestAlignmentScoreCombo:
    """Tests for alignment scoring with multiple factors."""

    def test_maximum_score_all_factors(self):
        """Test maximum score when post hits all factors."""
        goals = BusinessGoals(
            revenue_target=10000,
            current_mtd=7000,
            objectives=["AI automation", "Client acquisition"]
        )

        post_text = """
Thrilled to announce we've hit $7,000 in revenue this month!
Our AI automation service has acquired 3 new enterprise clients.
Scaling efficiently with innovative solutions.
        """

        score = calculate_alignment_score(post_text, goals)

        # Should hit maximum (40 + 30 + 30 = 100)
        assert score == 100

    def test_partial_score(self):
        """Test partial score with some factors."""
        goals = BusinessGoals(
            objectives=["Increase automation"]
        )

        post_text = """
Sharing insights on automation trends.
        """

        score = calculate_alignment_score(post_text, goals)

        # Should get partial score (objectives + strategic)
        assert 30 <= score <= 60

    def test_zero_score_no_match(self):
        """Test zero score when nothing matches."""
        goals = BusinessGoals()

        post_text = "Just a random thought."

        score = calculate_alignment_score(post_text, goals)

        assert score == 0


class TestAlignmentScoreCaseSensitivity:
    """Tests for case-insensitive matching."""

    def test_case_insensitive_revenue(self):
        """Test that revenue keywords are case-insensitive."""
        goals = BusinessGoals()

        test_cases = [
            "REVENUE is up",
            "Our Sales Are Growing",
            "Hit Our TARGET",
        ]

        for post_text in test_cases:
            score = calculate_alignment_score(post_text, goals)
            assert score >= 40

    def test_case_insensitive_objectives(self):
        """Test that objectives matching is case-insensitive."""
        goals = BusinessGoals(
            objectives=["AI Automation"]
        )

        post_text = "Our ai automation platform is live!"

        score = calculate_alignment_score(post_text, goals)

        assert score >= 30
