"""Unit tests for Business Goals Parser.

Tests parsing of Business_Goals.md for revenue targets and strategic objectives.
Expected to FAIL initially (TDD RED cycle).
"""

import pytest
from pathlib import Path
from ai_employee.utils.business_goals import BusinessGoalsParser, BusinessGoals


class TestParseRevenueTargets:
    """Tests for parsing revenue targets from Business_Goals.md."""

    def test_parse_revenue_targets(self, tmp_path):
        """Test parsing revenue target and current MTD from Business_Goals.md."""
        # Create mock Business_Goals.md
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
# Business Goals Q1 2026

## Revenue Targets
- **Q1 Target**: $10,000
- **Current MTD**: $4,500
- **Remaining**: $5,500

## Strategic Focus
- Increase client acquisition
- Improve automation
        """)

        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        assert goals.revenue_target == 10000
        assert goals.current_mtd == 4500
        assert goals.remaining == 5500

    def test_parse_revenue_with_different_formats(self, tmp_path):
        """Test parsing revenue with various number formats."""
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
## Revenue Targets
- Q1 Target: $15,000.00
- Current MTD: $7,250
        """)

        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        assert goals.revenue_target == 15000
        assert goals.current_mtd == 7250


class TestParseStrategicObjectives:
    """Tests for parsing strategic objectives."""

    def test_parse_strategic_objectives(self, tmp_path):
        """Test extracting strategic objectives list."""
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
# Business Goals

## Strategic Objectives
- Launch new AI automation service
- Acquire 5 enterprise clients
- Achieve $50K ARR by Q2
- Build personal brand on LinkedIn

## Other Section
- Something else
        """)

        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        assert len(goals.objectives) == 4
        assert "Launch new AI automation service" in goals.objectives
        assert "Acquire 5 enterprise clients" in goals.objectives
        assert "Achieve $50K ARR by Q2" in goals.objectives

    def test_parse_objectives_with_nested_bullets(self, tmp_path):
        """Test parsing objectives with nested bullet points."""
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
## Strategic Objectives
- Primary goal 1
  - Sub-goal A
  - Sub-goal B
- Primary goal 2
        """)

        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        # Should only capture top-level objectives
        assert len(goals.objectives) == 2
        assert "Primary goal 1" in goals.objectives
        assert "Primary goal 2" in goals.objectives


class TestHandleMissingGoals:
    """Tests for graceful handling of missing or incomplete goals."""

    def test_handle_missing_goals_file(self, tmp_path):
        """Test handling when Business_Goals.md doesn't exist."""
        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        # Should return defaults without crashing
        assert goals.revenue_target == 0
        assert goals.current_mtd == 0
        assert goals.objectives == []

    def test_handle_missing_revenue_section(self, tmp_path):
        """Test handling when revenue section is missing."""
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
# Business Goals

## Strategic Objectives
- Goal 1
- Goal 2
        """)

        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        assert goals.revenue_target == 0
        assert goals.current_mtd == 0
        assert len(goals.objectives) == 2

    def test_handle_missing_objectives_section(self, tmp_path):
        """Test handling when objectives section is missing."""
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
## Revenue Targets
- Q1 Target: $10,000
- Current MTD: $5,000
        """)

        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        assert goals.revenue_target == 10000
        assert goals.current_mtd == 5000
        assert goals.objectives == []

    def test_handle_malformed_revenue_values(self, tmp_path):
        """Test handling when revenue values are not numbers."""
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("""
## Revenue Targets
- Q1 Target: TBD
- Current MTD: Not tracked
        """)

        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        # Should default to 0 for unparseable values
        assert goals.revenue_target == 0
        assert goals.current_mtd == 0

    def test_handle_empty_file(self, tmp_path):
        """Test handling completely empty Business_Goals.md."""
        goals_file = tmp_path / "Business_Goals.md"
        goals_file.write_text("")

        parser = BusinessGoalsParser(vault_path=tmp_path)
        goals = parser.parse()

        assert goals.revenue_target == 0
        assert goals.current_mtd == 0
        assert goals.objectives == []


class TestBusinessGoalsModel:
    """Tests for BusinessGoals Pydantic model."""

    def test_business_goals_model_creation(self):
        """Test creating BusinessGoals model with valid data."""
        goals = BusinessGoals(
            revenue_target=10000,
            current_mtd=4500,
            remaining=5500,
            objectives=["Goal 1", "Goal 2"]
        )

        assert goals.revenue_target == 10000
        assert goals.current_mtd == 4500
        assert goals.remaining == 5500
        assert len(goals.objectives) == 2

    def test_business_goals_model_defaults(self):
        """Test BusinessGoals model with default values."""
        goals = BusinessGoals()

        assert goals.revenue_target == 0
        assert goals.current_mtd == 0
        assert goals.remaining == 0
        assert goals.objectives == []

    def test_business_goals_calculates_progress_percentage(self):
        """Test progress percentage calculation."""
        goals = BusinessGoals(
            revenue_target=10000,
            current_mtd=4500
        )

        assert goals.progress_percentage() == 45.0

    def test_progress_percentage_handles_zero_target(self):
        """Test progress percentage when target is 0."""
        goals = BusinessGoals(
            revenue_target=0,
            current_mtd=1000
        )

        assert goals.progress_percentage() == 0.0
