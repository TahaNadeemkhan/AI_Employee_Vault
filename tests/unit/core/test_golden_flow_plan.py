"""
Unit tests for Golden Flow Plan Generator with 4-dimension risk assessment.

Tests MUST fail initially (RED phase) until implementation is complete.
"""
import pytest
from pathlib import Path
from ai_employee.core.golden_flow_planner import (
    GoldenFlowPlanGenerator,
    RiskLevel,
    RiskAssessment,
)


@pytest.fixture
def vault_path(tmp_path):
    """Create temporary vault with Company_Handbook.md and Business_Goals.md"""
    vault = tmp_path / "vault"
    vault.mkdir()

    # Create Company_Handbook.md
    handbook = vault / "Company_Handbook.md"
    handbook.write_text("""---
approved_vendors:
  - CloudTools Inc
  - Microsoft
  - Google
team_members:
  - alice@company.com
  - bob@company.com
  - charlie@company.com
---

# Company Handbook

## Communication Guidelines
- Internal team emails are low risk
- External emails to existing clients are medium risk
- Public posts require approval

## Financial Guidelines
- Payments under $50 to approved vendors: auto-approve
- Payments $50-$100: require approval
- Payments over $100: always require approval
- New vendors always require approval
""")

    # Create Business_Goals.md
    goals = vault / "Business_Goals.md"
    goals.write_text("""---
revenue_target: 10000
current_mtd: 4500
active_clients:
  - clienta@company.com
  - clientb@company.com
---

# Business Goals Q1 2026

## Revenue Targets
- Q1 Target: $10,000
- Current MTD: $4,500

## Strategic Objectives
1. Increase LinkedIn presence
2. Automate client communications
3. Reduce approval bottlenecks
""")

    return vault


class TestFinancialRiskAssessment:
    """Test financial risk assessment logic"""

    def test_low_risk_zero_amount(self, vault_path):
        """Task with $0 should be LOW risk"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Email client A with project update"
        risk = generator.assess_financial_risk(task)

        assert risk == RiskLevel.LOW, "Zero amount should be LOW risk"

    def test_low_risk_small_approved_vendor(self, vault_path):
        """Small payment to approved vendor should be LOW risk"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Pay $30 to CloudTools Inc for monthly subscription"
        risk = generator.assess_financial_risk(task)

        assert risk == RiskLevel.LOW, "Small payment to approved vendor should be LOW"

    def test_medium_risk_mid_amount(self, vault_path):
        """Payment $50-$100 should be MEDIUM risk"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Pay $75 to Microsoft for Azure credits"
        risk = generator.assess_financial_risk(task)

        assert risk == RiskLevel.MEDIUM, "Mid-range payment should be MEDIUM risk"

    def test_high_risk_large_amount(self, vault_path):
        """Payment >$100 should be HIGH risk"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Pay $299 to NewVendor Inc for project management software"
        risk = generator.assess_financial_risk(task)

        assert risk == RiskLevel.HIGH, "Payment >$100 should be HIGH risk"

    def test_high_risk_new_vendor(self, vault_path):
        """New vendor should always be HIGH risk"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Pay $25 to UnknownVendor LLC"
        risk = generator.assess_financial_risk(task)

        assert risk == RiskLevel.HIGH, "New vendor should be HIGH risk even with small amount"


class TestCommunicationRiskAssessment:
    """Test communication risk assessment logic"""

    def test_low_risk_internal_team(self, vault_path):
        """Email to team member should be LOW risk"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Email alice@company.com with sprint retrospective notes"
        risk = generator.assess_communication_risk(task)

        assert risk == RiskLevel.LOW, "Internal team email should be LOW risk"

    def test_low_risk_existing_client(self, vault_path):
        """Email to existing client should be LOW risk"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Email clienta@company.com with invoice"
        risk = generator.assess_communication_risk(task)

        assert risk == RiskLevel.LOW, "Existing client email should be LOW risk"

    def test_high_risk_public_post(self, vault_path):
        """Public LinkedIn post should be HIGH risk"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Post on LinkedIn about our revenue growth"
        risk = generator.assess_communication_risk(task)

        assert risk == RiskLevel.HIGH, "Public post should be HIGH risk"

    def test_medium_risk_new_contact(self, vault_path):
        """Email to new external contact should be MEDIUM risk"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Email newlead@prospect.com with sales pitch"
        risk = generator.assess_communication_risk(task)

        assert risk == RiskLevel.MEDIUM, "New external contact should be MEDIUM risk"


class TestIrreversibilityRiskAssessment:
    """Test irreversibility risk assessment logic"""

    def test_low_risk_draft(self, vault_path):
        """Draft actions should be LOW risk (reversible)"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Create draft email for client update"
        risk = generator.assess_irreversibility_risk(task)

        assert risk == RiskLevel.LOW, "Draft action should be LOW risk"

    def test_low_risk_read_only(self, vault_path):
        """Read-only actions should be LOW risk"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Read client history and create summary"
        risk = generator.assess_irreversibility_risk(task)

        assert risk == RiskLevel.LOW, "Read-only should be LOW risk"

    def test_high_risk_send_external(self, vault_path):
        """Sending external email should be HIGH risk (irreversible)"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Send email to client@external.com with contract terms"
        risk = generator.assess_irreversibility_risk(task)

        assert risk == RiskLevel.HIGH, "External send should be HIGH risk"

    def test_high_risk_payment(self, vault_path):
        """Payment should be HIGH risk (irreversible)"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Pay $500 to vendor"
        risk = generator.assess_irreversibility_risk(task)

        assert risk == RiskLevel.HIGH, "Payment should be HIGH risk"

    def test_high_risk_public_post(self, vault_path):
        """Public posting should be HIGH risk (irreversible)"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Publish LinkedIn post about company news"
        risk = generator.assess_irreversibility_risk(task)

        assert risk == RiskLevel.HIGH, "Public post should be HIGH risk"


class TestPolicyComplianceAssessment:
    """Test policy compliance assessment logic"""

    def test_high_risk_no_handbook(self, tmp_path):
        """No handbook should return HIGH risk (can't verify)"""
        vault = tmp_path / "empty_vault"
        vault.mkdir()

        generator = GoldenFlowPlanGenerator(vault)

        task = "Pay vendor"
        risk = generator.assess_policy_compliance(task)

        assert risk == RiskLevel.HIGH, "No handbook should be HIGH risk"

    def test_low_risk_compliant(self, vault_path):
        """Task following handbook should be LOW risk"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task = "Email team member with update"
        risk = generator.assess_policy_compliance(task)

        assert risk == RiskLevel.LOW, "Compliant task should be LOW risk"


class TestRiskAssessmentCombination:
    """Test combined risk assessment and approval requirements"""

    def test_requires_approval_any_high(self, vault_path):
        """ANY dimension HIGH = requires approval"""
        generator = GoldenFlowPlanGenerator(vault_path)

        # HIGH financial risk
        task_file = vault_path / "Needs_Action" / "payment.md"
        task_file.parent.mkdir(parents=True, exist_ok=True)
        task_file.write_text("Pay $299 to NewVendor Inc")

        result = generator.create_plan(task_file)

        assert result['requires_approval'] is True, "HIGH financial risk should require approval"
        assert result['risk_assessment']['financial'] == RiskLevel.HIGH.value

    def test_requires_approval_any_medium(self, vault_path):
        """ANY dimension MEDIUM = requires approval"""
        generator = GoldenFlowPlanGenerator(vault_path)

        # MEDIUM financial risk
        task_file = vault_path / "Needs_Action" / "payment.md"
        task_file.parent.mkdir(parents=True, exist_ok=True)
        task_file.write_text("Pay $75 to Microsoft for Azure")

        result = generator.create_plan(task_file)

        assert result['requires_approval'] is True, "MEDIUM financial risk should require approval"
        assert result['risk_assessment']['financial'] == RiskLevel.MEDIUM.value

    def test_no_approval_all_low(self, vault_path):
        """All dimensions LOW = no approval needed"""
        generator = GoldenFlowPlanGenerator(vault_path)

        # All LOW risk
        task_file = vault_path / "Needs_Action" / "read.md"
        task_file.parent.mkdir(parents=True, exist_ok=True)
        task_file.write_text("Read client history and create internal summary for alice@company.com")

        result = generator.create_plan(task_file)

        assert result['requires_approval'] is False, "All LOW should not require approval"


class TestHandbookLoading:
    """Test Company_Handbook.md and Business_Goals.md loading"""

    def test_loads_handbook(self, vault_path):
        """Generator MUST load Company_Handbook.md"""
        generator = GoldenFlowPlanGenerator(vault_path)

        assert generator.handbook is not None, "Handbook should be loaded"
        assert 'approved_vendors' in generator.handbook, "Should have approved_vendors"
        assert 'CloudTools Inc' in generator.handbook['approved_vendors'], "Should load vendors"

    def test_loads_business_goals(self, vault_path):
        """Generator MUST load Business_Goals.md"""
        generator = GoldenFlowPlanGenerator(vault_path)

        assert generator.goals is not None, "Goals should be loaded"
        assert 'active_clients' in generator.goals, "Should have active_clients"
        assert 'clienta@company.com' in generator.goals['active_clients'], "Should load clients"


class TestPlanGeneration:
    """Test complete Plan.md generation"""

    def test_generates_plan_with_correct_format(self, vault_path):
        """Plan.md should have correct YAML frontmatter and structure"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task_file = vault_path / "Needs_Action" / "test_task.md"
        task_file.parent.mkdir(parents=True, exist_ok=True)
        task_file.write_text("Email client A with project status update")

        result = generator.create_plan(task_file)

        assert result['plan_path'].exists(), "Plan file should be created"
        assert result['requires_approval'] is not None, "Should have approval decision"
        assert 'financial' in result['risk_assessment'], "Should have financial risk"
        assert 'communication' in result['risk_assessment'], "Should have communication risk"
        assert 'irreversibility' in result['risk_assessment'], "Should have irreversibility risk"
        assert 'policy' in result['risk_assessment'], "Should have policy risk"

    def test_plan_saved_to_plans_folder(self, vault_path):
        """Plan.md should be saved to /Plans folder"""
        generator = GoldenFlowPlanGenerator(vault_path)

        task_file = vault_path / "Needs_Action" / "test_task.md"
        task_file.parent.mkdir(parents=True, exist_ok=True)
        task_file.write_text("Test task content")

        result = generator.create_plan(task_file)

        expected_path = vault_path / "Plans" / f"PLAN_{task_file.stem}.md"
        assert result['plan_path'] == expected_path, "Plan should be in /Plans folder"
        assert expected_path.exists(), "Plan file should exist"
