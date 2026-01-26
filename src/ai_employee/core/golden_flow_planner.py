"""
Golden Flow Plan Generator with 4-Dimension Risk Assessment.

Replaces regex-based ActionAnalyzer with context-aware decision making.
"""
from pathlib import Path
from enum import Enum
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional
import re
import yaml


class RiskLevel(Enum):
    """Risk level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class RiskAssessment:
    """Risk assessment across 4 dimensions"""
    financial: RiskLevel
    communication: RiskLevel
    irreversibility: RiskLevel
    policy: RiskLevel

    def requires_approval(self) -> bool:
        """ANY dimension MEDIUM or HIGH = APPROVAL"""
        return any([
            self.financial in [RiskLevel.MEDIUM, RiskLevel.HIGH],
            self.communication in [RiskLevel.MEDIUM, RiskLevel.HIGH],
            self.irreversibility in [RiskLevel.MEDIUM, RiskLevel.HIGH],
            self.policy in [RiskLevel.MEDIUM, RiskLevel.HIGH],
        ])


class GoldenFlowPlanGenerator:
    """
    Agent-based plan generation with context awareness.

    Reads Company_Handbook.md and Business_Goals.md for decision-making.
    """

    def __init__(self, vault_path: Path):
        self.vault_path = Path(vault_path)
        self.handbook = self._load_handbook()
        self.goals = self._load_business_goals()

    def _load_handbook(self) -> Dict:
        """Load and parse Company_Handbook.md"""
        path = self.vault_path / "Company_Handbook.md"
        if not path.exists():
            return {}

        content = path.read_text()
        return self._parse_handbook(content)

    def _parse_handbook(self, content: str) -> Dict:
        """Parse Company_Handbook.md YAML frontmatter + content"""
        # Extract YAML frontmatter
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                try:
                    frontmatter = yaml.safe_load(parts[1])
                    return frontmatter if frontmatter else {}
                except yaml.YAMLError:
                    return {}
        return {}

    def _load_business_goals(self) -> Dict:
        """Load and parse Business_Goals.md"""
        path = self.vault_path / "Business_Goals.md"
        if not path.exists():
            return {}

        content = path.read_text()
        return self._parse_business_goals(content)

    def _parse_business_goals(self, content: str) -> Dict:
        """Parse Business_Goals.md YAML frontmatter"""
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                try:
                    frontmatter = yaml.safe_load(parts[1])
                    return frontmatter if frontmatter else {}
                except yaml.YAMLError:
                    return {}
        return {}

    def _extract_amount(self, text: str) -> float:
        """Extract dollar amount from text"""
        # Match $123, $1,234, $1234.56
        matches = re.findall(r'\$\s*([0-9,]+(?:\.[0-9]{2})?)', text)
        if matches:
            # Take the first match and remove commas
            amount_str = matches[0].replace(',', '')
            try:
                return float(amount_str)
            except ValueError:
                return 0.0
        return 0.0

    def _extract_recipient(self, text: str) -> Optional[str]:
        """Extract email or company name from text"""
        # Extract email
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
        if email_match:
            return email_match.group(0)

        # Extract company name (handles both "Cloud Tools Inc" and "CloudTools Inc")
        # Pattern: One or more capitalized words followed by Inc/LLC/Corp/Ltd
        company_match = re.search(r'([A-Z][a-zA-Z]*(?:\s+[A-Z][a-zA-Z]*)*\s+(?:Inc|LLC|Corp|Ltd))', text)
        if company_match:
            return company_match.group(0)

        return None

    def assess_financial_risk(self, task_content: str) -> RiskLevel:
        """
        Financial Risk Assessment:
        - LOW: $0 OR (<$50 AND recurring vendor)
        - MEDIUM: $50-$100 to any recipient
        - HIGH: >$100 OR new payee
        """
        amount = self._extract_amount(task_content)
        recipient = self._extract_recipient(task_content)

        if amount == 0:
            return RiskLevel.LOW

        approved_vendors = self.handbook.get('approved_vendors', [])
        is_approved = recipient in approved_vendors if recipient else False

        if amount > 100:
            return RiskLevel.HIGH
        elif amount >= 50:
            return RiskLevel.MEDIUM
        elif amount < 50 and is_approved:
            return RiskLevel.LOW
        else:
            # New payee with <$50
            return RiskLevel.HIGH

    def assess_communication_risk(self, task_content: str) -> RiskLevel:
        """
        Communication Risk:
        - LOW: Internal team OR existing client OR no communication
        - MEDIUM: External individual (first-time)
        - HIGH: New contact OR broadcast/public
        """
        content_lower = task_content.lower()

        # First, check if task involves communication
        communication_keywords = ['email', 'send', 'message', 'reply', 'respond', 'notify', 'post', 'publish', 'tweet', 'share']
        has_communication = any(kw in content_lower for kw in communication_keywords)

        # If no communication involved (e.g., just payment), risk is LOW
        if not has_communication:
            return RiskLevel.LOW

        # Check for public/broadcast keywords
        public_keywords = ['post', 'public', 'linkedin', 'twitter', 'broadcast', 'social media']
        if any(kw in content_lower for kw in public_keywords):
            return RiskLevel.HIGH

        # Extract recipient for communication tasks
        recipient = self._extract_recipient(task_content)

        # Check team members
        team_members = self.handbook.get('team_members', [])
        if recipient and recipient in team_members:
            return RiskLevel.LOW

        # Check existing clients
        active_clients = self.goals.get('active_clients', [])
        if recipient and recipient in active_clients:
            return RiskLevel.LOW

        # External first-time
        if recipient:
            return RiskLevel.MEDIUM

        return RiskLevel.LOW

    def assess_irreversibility_risk(self, task_content: str) -> RiskLevel:
        """
        Irreversibility Risk:
        - LOW: draft, save, internal doc, read-only
        - MEDIUM: internal send (can follow up)
        - HIGH: external send, public post, payment, deletion
        """
        content_lower = task_content.lower()

        # LOW (reversible)
        low_keywords = ['draft', 'create', 'save', 'update', 'edit', 'read']
        if any(kw in content_lower for kw in low_keywords):
            return RiskLevel.LOW

        # HIGH (irreversible)
        high_keywords = [
            'send', 'publish', 'post', 'pay', 'payment',
            'transfer', 'delete', 'cancel', 'remove'
        ]
        if any(kw in content_lower for kw in high_keywords):
            # Check if it's internal (MEDIUM) or external (HIGH)
            recipient = self._extract_recipient(task_content)
            team_members = self.handbook.get('team_members', [])

            if recipient and recipient in team_members:
                return RiskLevel.MEDIUM  # Internal send
            else:
                return RiskLevel.HIGH  # External send or public action

        return RiskLevel.LOW  # Default safe

    def assess_policy_compliance(self, task_content: str) -> RiskLevel:
        """
        Policy Compliance:
        - LOW: Compliant with all policies
        - MEDIUM: Edge case not covered
        - HIGH: Violates policy OR ambiguous (no handbook)
        """
        if not self.handbook:
            return RiskLevel.HIGH  # No handbook = can't verify

        # For now, default to LOW if handbook exists
        # Can be extended with specific policy checks
        return RiskLevel.LOW

    def create_plan(self, task_file: Path) -> dict:
        """
        Main entry point - Golden Flow pattern

        Returns:
            dict with plan_path, requires_approval, risk_assessment
        """
        content = task_file.read_text()

        # Assess all 4 dimensions
        risk = RiskAssessment(
            financial=self.assess_financial_risk(content),
            communication=self.assess_communication_risk(content),
            irreversibility=self.assess_irreversibility_risk(content),
            policy=self.assess_policy_compliance(content)
        )

        # Generate Plan.md content
        plan_content = self._generate_plan_markdown(
            task_file=task_file,
            content=content,
            risk=risk
        )

        # Write plan file
        plans_dir = self.vault_path / "Plans"
        plans_dir.mkdir(exist_ok=True)

        plan_path = plans_dir / f"PLAN_{task_file.stem}.md"
        plan_path.write_text(plan_content)

        return {
            'plan_path': plan_path,
            'requires_approval': risk.requires_approval(),
            'risk_assessment': {
                'financial': risk.financial.value,
                'communication': risk.communication.value,
                'irreversibility': risk.irreversibility.value,
                'policy': risk.policy.value,
            }
        }

    def _generate_plan_markdown(self, task_file: Path, content: str, risk: RiskAssessment) -> str:
        """Generate Plan.md content with risk assessment"""
        timestamp = datetime.now().isoformat()

        # Risk indicators
        def risk_icon(level: RiskLevel) -> str:
            if level == RiskLevel.HIGH:
                return "🔴"
            elif level == RiskLevel.MEDIUM:
                return "🟡"
            else:
                return "🟢"

        risk_summary = f"""## Risk Assessment

**Golden Flow Analysis:**

- {risk_icon(risk.financial)} **Financial Risk:** {risk.financial.value.upper()}
- {risk_icon(risk.communication)} **Communication Risk:** {risk.communication.value.upper()}
- {risk_icon(risk.irreversibility)} **Irreversibility:** {risk.irreversibility.value.upper()}
- {risk_icon(risk.policy)} **Policy Compliance:** {risk.policy.value.upper()}

**Decision:** {"⚠️ **REQUIRES APPROVAL**" if risk.requires_approval() else "✅ **AUTO-APPROVED**"}
"""

        plan_md = f"""---
source_file: {task_file.name}
created: {timestamp}
status: {"pending_approval" if risk.requires_approval() else "ready"}
requires_approval: {str(risk.requires_approval()).lower()}
risk_financial: {risk.financial.value}
risk_communication: {risk.communication.value}
risk_irreversibility: {risk.irreversibility.value}
risk_policy: {risk.policy.value}
---

# Plan: {task_file.stem}

{risk_summary}

## Objective

{self._extract_objective(content)}

## Original Request

```
{content[:500]}{"..." if len(content) > 500 else ""}
```

## Execution Steps

- [ ] Analyze task requirements
- [ ] Check Company_Handbook.md for policies
- [ ] Execute task actions
- [ ] Log completion in audit log
- [ ] Move source file to Done folder

---
*Generated by AI Employee Golden Flow Planner (Silver Tier)*
"""
        return plan_md

    def _extract_objective(self, content: str) -> str:
        """Extract objective from content"""
        lines = content.strip().split('\n')
        for line in lines[:10]:
            clean_line = line.strip('#').strip()
            if clean_line and len(clean_line) > 10:
                return clean_line[:200]
        return "Process the task described in the source file"
