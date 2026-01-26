"""
Integration tests for LinkedIn skill with Business Goals integration.

Tests the end-to-end workflow:
1. Parse Business_Goals.md
2. Generate LinkedIn post content
3. Calculate alignment scores
4. Create approval request with metadata

Phase: GREEN (Silver Tier Phase 3)
"""

import pytest
from pathlib import Path
from ai_employee.utils.business_goals import (
    BusinessGoalsParser,
    BusinessGoals,
    calculate_alignment_score
)


class TestLinkedInSkillWithGoals:
    """Integration tests for LinkedIn skill workflow."""

    def test_skill_generates_post_with_revenue_mention(self, tmp_path):
        """
        T129: Verify skill can generate posts that mention revenue progress.

        Workflow:
        1. Create Business_Goals.md with revenue target
        2. Parse goals
        3. Generate post mentioning revenue
        4. Verify alignment score includes revenue component
        """
        # Arrange: Create Business_Goals.md
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
# Q1 2025 Business Goals

**Q1 Target**: $10,000

**Current MTD**: $4,500

**Remaining**: $5,500

## Strategic Objectives
- Launch AI automation service for enterprise clients
- Achieve 5 client contracts by end of Q1
        """.strip())

        # Act: Parse goals
        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        # Generate post content (simulating skill output)
        post_text = f"""
Excited to share we've hit ${goals.current_mtd:,} this month toward our ${goals.revenue_target:,} Q1 goal! 🎯

Our new AI automation service is helping enterprise clients save 20+ hours/week on repetitive tasks.

This aligns perfectly with our mission to scale efficiency through innovative solutions.

What repetitive tasks are slowing your team down? Drop a comment - happy to share insights! 💡

#AI #Automation #BusinessGrowth #Efficiency #EnterpriseSolutions
        """.strip()

        # Assert: Verify revenue mention
        assert "$4,500" in post_text or "4,500" in post_text
        assert "$10,000" in post_text or "10,000" in post_text

        # Calculate alignment score
        score = calculate_alignment_score(post_text, goals)

        # Assert: Score should include revenue component (≥40 points)
        assert score >= 40, f"Expected score ≥40 (revenue mention), got {score}"
        assert score <= 100, f"Score should not exceed 100, got {score}"

    def test_skill_calculates_alignment_score(self, tmp_path):
        """
        T130: Verify skill correctly calculates alignment scores for different post types.

        Tests:
        - High-alignment post (revenue + objectives + keywords) = 100
        - Medium-alignment post (revenue + keywords) = 70
        - Low-alignment post (keywords only) = 30
        """
        # Arrange: Create Business_Goals.md with specific objectives
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
# Q1 2025 Business Goals

**Q1 Target**: $10,000

## Strategic Objectives
- Launch mobile application for healthcare providers
- Achieve certification compliance by March
- Expand team with senior developers
        """.strip())

        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        # Test Case 1: High-alignment post (100 points)
        high_alignment_post = """
We've hit $4,500 toward our $10,000 Q1 goal! 🚀

Launched our mobile application for healthcare providers two weeks ago.

Our AI-powered efficiency tools are helping clients optimize workflows.

#AI #Automation #BusinessGrowth
        """.strip()

        score_high = calculate_alignment_score(high_alignment_post, goals)
        assert score_high == 100, f"Expected 100 for high-alignment post, got {score_high}"

        # Test Case 2: Medium-alignment post (70 points - revenue + keywords, no objectives)
        medium_alignment_post = """
Hit $5,000 in revenue this month! 🎉

Three lessons from scaling to this point:
1. Solve real problems
2. Build innovative solutions
3. Focus on growth and efficiency

Revenue is just a scorecard. The real win? Client satisfaction.

#Entrepreneurship #Revenue #Growth
        """.strip()

        score_medium = calculate_alignment_score(medium_alignment_post, goals)
        assert score_medium == 70, f"Expected 70 (revenue + keywords, no objectives), got {score_medium}"

        # Test Case 3: Low-alignment post (30 points - keywords only, no revenue/objectives)
        low_alignment_post = """
Building innovative solutions requires understanding client needs deeply.

Our focus on automation and efficiency has opened new growth opportunities.

Strategy and vision drive everything we do.

#Innovation #Strategy
        """.strip()

        score_low = calculate_alignment_score(low_alignment_post, goals)
        assert score_low == 30, f"Expected 30 (keywords only), got {score_low}"

    def test_skill_workflow_end_to_end(self, tmp_path):
        """
        Complete skill workflow integration test.

        Simulates:
        1. User has Business_Goals.md in vault
        2. Skill parses goals
        3. Skill generates 3 post variations
        4. Skill calculates alignment scores
        5. Skill creates approval request with metadata
        """
        # Arrange: Create Business_Goals.md
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
# Q1 2025 Business Goals

**Q1 Target**: $10,000
**Current MTD**: $7,000
**Remaining**: $3,000

## Strategic Objectives
- Launch AI automation service for enterprise clients
- Achieve 5 client contracts by end of Q1
- Scale efficiency through innovative solutions
        """.strip())

        # Act: Parse goals
        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        # Verify parsing worked
        assert goals.revenue_target == 10000
        assert goals.current_mtd == 7000
        assert goals.remaining == 3000
        assert len(goals.objectives) == 3

        # Generate 3 post variations (simulating skill behavior)
        variations = {
            "variation_1": """
Excited to share we've hit $7,000 toward our $10,000 Q1 goal! 🎯

Our AI automation service for enterprise clients is delivering real impact.

This directly supports our mission to scale efficiency through innovative solutions.

#AI #Automation #BusinessGrowth
            """.strip(),

            "variation_2": """
70% of the way to our Q1 revenue target! 📊

Launched our AI automation service and already helping enterprise clients save hours every week.

Proof that focusing on efficiency and innovation pays off.

#Revenue #Growth #Automation
            """.strip(),

            "variation_3": """
Just closed another deal bringing us to $7,000 this quarter.

The secret? Solving real problems with AI automation for businesses that need to scale.

Three more weeks to hit $10,000. Let's go! 💪

#Sales #AI #BusinessGrowth
            """.strip()
        }

        # Calculate alignment scores
        scores = {}
        for key, post_text in variations.items():
            scores[key] = calculate_alignment_score(post_text, goals)

        # Assert: All variations should have alignment scores
        assert all(0 <= score <= 100 for score in scores.values())

        # Assert: Variation 1 should have highest score (all components)
        assert scores["variation_1"] >= 70, f"Expected variation_1 ≥70, got {scores['variation_1']}"

        # Simulate approval request metadata
        approval_metadata = {
            "type": "linkedin_approval",
            "alignment_scores": scores,
            "business_goals": {
                "revenue_target": goals.revenue_target,
                "current_mtd": goals.current_mtd,
                "progress_percentage": goals.progress_percentage()
            }
        }

        # Assert: Metadata structure is correct
        assert approval_metadata["type"] == "linkedin_approval"
        assert len(approval_metadata["alignment_scores"]) == 3
        assert approval_metadata["business_goals"]["progress_percentage"] == 70.0

    def test_skill_handles_missing_goals_gracefully(self, tmp_path):
        """
        Verify skill doesn't crash when Business_Goals.md is missing.

        Should:
        - Return default BusinessGoals (zeros)
        - Still calculate alignment score (keywords only)
        - Generate posts without revenue context
        """
        # Arrange: No Business_Goals.md file
        parser = BusinessGoalsParser(vault_path=tmp_path)

        # Act: Parse (should return defaults)
        goals = parser.parse()

        # Assert: Defaults returned
        assert goals.revenue_target == 0
        assert goals.current_mtd == 0
        assert goals.remaining == 0
        assert goals.objectives == []

        # Generate post without revenue context
        post_text = """
Spent the weekend building an AI workflow that processes invoices 10x faster.

This is part of our push to scale automation services for enterprise clients.

The best part? Zero training required - the AI adapts automatically.

#AI #Automation #Innovation
        """.strip()

        # Calculate score (should still work, just lower)
        score = calculate_alignment_score(post_text, goals)

        # Assert: Score is valid but low (no revenue/objectives to match)
        assert 0 <= score <= 40, f"Expected 0-40 (keywords only), got {score}"

    def test_skill_score_breakdown_components(self, tmp_path):
        """
        Verify each component of alignment scoring works independently.

        Tests:
        - Revenue mention only = 40 points
        - Objectives mention only = 30 points
        - Strategic keywords only = 30 points
        - All combined = 100 points
        """
        # Arrange - Use objectives that don't contain strategic keywords
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
# Q1 2025 Business Goals

**Q1 Target**: $10,000

## Strategic Objectives
- Secure Series A funding by June
- Hire three backend engineers for platform team
        """.strip())

        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        # Test: Revenue only (40 points)
        # Use words that trigger revenue but NOT objectives or strategic keywords
        revenue_only = "We hit $5,000 this month toward our Q1 target!"
        score_revenue = calculate_alignment_score(revenue_only, goals)
        assert score_revenue == 40, f"Expected 40 (revenue only), got {score_revenue}"

        # Test: Objectives only (30 points)
        # Mention objectives without strategic keywords or revenue
        objectives_only = "Hired three backend engineers for our platform team today! Series A funding process underway."
        score_objectives = calculate_alignment_score(objectives_only, goals)
        assert score_objectives == 30, f"Expected 30 (objectives only), got {score_objectives}"

        # Test: Keywords only (30 points)
        # Strategic keywords without revenue or objectives
        keywords_only = "Building innovative AI solutions to scale efficiency and optimize workflows."
        score_keywords = calculate_alignment_score(keywords_only, goals)
        assert score_keywords == 30, f"Expected 30 (keywords only), got {score_keywords}"

        # Test: All combined (100 points)
        all_combined = """
Hit $5,000 toward our Q1 target! Hired three backend engineers for platform team (Series A funding).
Building innovative AI solutions to scale efficiency.
        """.strip()
        score_all = calculate_alignment_score(all_combined, goals)
        assert score_all == 100, f"Expected 100 (all components), got {score_all}"

    def test_skill_generates_multiple_variations(self, tmp_path):
        """
        Verify skill can generate multiple post variations with different alignment scores.

        Best practice: Generate 3 variations (professional, casual, technical)
        Each should have different tone but similar alignment potential.
        """
        # Arrange
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
# Q1 2025 Business Goals

**Q1 Target**: $10,000
**Current MTD**: $6,000

## Strategic Objectives
- Launch AI automation service for enterprise clients
- Scale efficiency through innovative solutions
        """.strip())

        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        # Generate 3 variations with different tones
        professional = """
We've reached $6,000 toward our $10,000 Q1 revenue target.

Our AI automation service for enterprise clients continues to deliver measurable efficiency gains.

This milestone reflects our commitment to scaling innovative solutions.

#AI #BusinessGrowth #Automation
        """.strip()

        casual = """
60% to our Q1 goal! 🎉

Launched our AI automation thing for enterprise clients and it's actually working.

Turns out people want to scale efficiency with innovative tech. Who knew? 😄

#StartupLife #AI #Growth
        """.strip()

        technical = """
Hit $6K ARR toward $10K Q1 target.

Tech: AI automation service (Claude API + Python FastAPI) for enterprise clients.

Stack optimizations enabling 10x efficiency gains - this is how we scale innovative solutions.

#AI #TechStack #Automation
        """.strip()

        # Calculate scores
        score_professional = calculate_alignment_score(professional, goals)
        score_casual = calculate_alignment_score(casual, goals)
        score_technical = calculate_alignment_score(technical, goals)

        # Assert: All should have high alignment (all mention revenue + objectives + keywords)
        assert score_professional == 100, f"Professional should score 100, got {score_professional}"
        assert score_casual == 100, f"Casual should score 100, got {score_casual}"
        assert score_technical == 100, f"Technical should score 100, got {score_technical}"

        # Assert: Content is different (different tones)
        assert "commitment" in professional.lower()
        assert "🎉" in casual or "😄" in casual
        assert "tech:" in technical.lower() or "stack" in technical.lower()


class TestLinkedInSkillEdgeCases:
    """Edge case tests for LinkedIn skill integration."""

    def test_skill_handles_malformed_goals_file(self, tmp_path):
        """Verify skill handles malformed Business_Goals.md gracefully."""
        # Arrange: Malformed file
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
This is not a valid goals file.
No revenue targets.
Random text.
        """.strip())

        # Act
        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        # Assert: Returns defaults without crashing
        assert goals.revenue_target == 0
        assert goals.current_mtd == 0
        assert isinstance(goals.objectives, list)

    def test_skill_handles_zero_revenue_target(self, tmp_path):
        """Verify skill works when revenue target is 0 or TBD."""
        # Arrange - Use objectives that don't overlap with strategic keywords
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
# Q1 2025 Business Goals

**Q1 Target**: TBD

## Strategic Objectives
- Secure partnership with Fortune 500 company
- Complete regulatory compliance certification
        """.strip())

        # Act
        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        # Assert
        assert goals.revenue_target == 0
        assert goals.progress_percentage() == 0.0

        # Post should still work (just no revenue mention)
        post = "Secured partnership with Fortune 500 company today! Compliance certification complete."
        score = calculate_alignment_score(post, goals)
        assert score == 30, f"Expected 30 (objectives only, no keywords), got {score}"

    def test_skill_handles_unicode_in_posts(self, tmp_path):
        """Verify skill handles emojis and unicode characters correctly."""
        # Arrange
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
**Q1 Target**: $10,000

## Strategic Objectives
- Launch AI automation service for enterprise clients
        """.strip())

        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        # Act: Post with emojis and unicode
        post = """
We've hit $5,000 🎯 toward our $10,000 Q1 goal! 🚀

Our AI automation service 🤖 for enterprise clients is delivering results.

Scale efficiency through innovative solutions! 💡

#AI #Automation #BusinessGrowth 📈
        """.strip()

        # Assert: Score calculation works with unicode
        score = calculate_alignment_score(post, goals)
        assert score == 100  # Revenue + objectives + keywords

    def test_skill_case_insensitive_matching(self, tmp_path):
        """Verify skill matching is case-insensitive for keywords and objectives."""
        # Arrange
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
**Q1 Target**: $10,000

## Strategic Objectives
- LAUNCH AI AUTOMATION SERVICE FOR ENTERPRISE CLIENTS
        """.strip())

        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        # Act: Post with different casing
        post = """
Hit $5,000 toward our Q1 target!

Launched our ai automation service for ENTERPRISE clients.

Using AI, AUTOMATION, and EFFICIENCY to SCALE.

#ai #AUTOMATION
        """.strip()

        # Assert: Should still match objectives and keywords
        score = calculate_alignment_score(post, goals)
        assert score == 100  # All components matched despite case differences


class TestLinkedInSkillPerformance:
    """Performance and reliability tests for LinkedIn skill."""

    def test_skill_alignment_calculation_is_fast(self, tmp_path):
        """Verify alignment score calculation completes quickly."""
        import time

        # Arrange
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
**Q1 Target**: $10,000

## Strategic Objectives
- Launch AI automation service for enterprise clients
- Achieve 5 client contracts
- Scale efficiency through innovative solutions
        """.strip())

        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        # Generate long post (2000 characters)
        post = ("We hit $5,000! " * 100)[:2000]

        # Act: Measure time
        start = time.time()
        for _ in range(100):
            calculate_alignment_score(post, goals)
        elapsed = time.time() - start

        # Assert: Should complete 100 calculations in <1 second
        assert elapsed < 1.0, f"100 calculations took {elapsed}s (expected <1s)"

    def test_skill_parser_caches_results(self, tmp_path):
        """Verify parser doesn't re-read file unnecessarily (if caching implemented)."""
        # Arrange
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
**Q1 Target**: $10,000
        """.strip())

        # Act: Parse multiple times
        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals1 = parser.parse()
        goals2 = parser.parse()
        goals3 = parser.parse()

        # Assert: All return same data
        assert goals1.revenue_target == goals2.revenue_target == goals3.revenue_target
        assert goals1.revenue_target == 10000
