# Decision Tree for Approval Requirements

This reference provides the detailed decision logic for determining when actions require human approval.

## Decision Flow

```
START: New task file in /Needs_Action
  ↓
Read Task + Company_Handbook.md + Business_Goals.md
  ↓
Assess 4 Risk Dimensions
  ├─→ Financial Risk
  ├─→ Communication Risk
  ├─→ Irreversibility Risk
  └─→ Policy Compliance
  ↓
ANY dimension HIGH or MEDIUM?
  ├─→ YES: Create Approval Request
  └─→ NO: Auto-Execute

## Dimension 1: Financial Risk

### Assessment Questions:
1. Does this involve spending money?
2. What is the amount?
3. Is the recipient a known/approved vendor?

### Risk Levels:
- **LOW**: $0 OR (<$50 AND recurring vendor)
- **MEDIUM**: $50-$100 to any recipient
- **HIGH**: >$100 OR any amount to NEW payee

### Approval Decision:
- LOW → Auto-execute allowed
- MEDIUM → Require approval
- HIGH → Require approval

### Data Sources:
- Check `Company_Handbook.md` section "Approved Vendors"
- Check `Business_Goals.md` for subscription costs
- Parse amount from task file using regex: `\$(\d+(?:,\d{3})*(?:\.\d{2})?)`

## Dimension 2: Communication Risk

### Assessment Questions:
1. Who is the recipient?
2. Is this person/entity in our records?
3. What is the scope (individual vs broadcast)?

### Risk Levels:
- **LOW**: Internal team member OR existing client (individual)
- **MEDIUM**: External contact (individual, first time)
- **HIGH**: New contact OR broadcast/public post

### Approval Decision:
- LOW → Auto-execute allowed
- MEDIUM → Require approval
- HIGH → Require approval

### Data Sources:
- Check `Business_Goals.md` section "Active Clients" for known contacts
- Check `Company_Handbook.md` section "Team Members"
- Look for keywords in task: "public", "post", "broadcast", "all", "newsletter"

## Dimension 3: Irreversibility Risk

### Assessment Questions:
1. Can this action be undone?
2. Does it have external visibility?
3. Are there side effects?

### Risk Levels:
- **LOW**: Draft, save, internal document, read-only operations
- **MEDIUM**: Internal send (can be followed up)
- **HIGH**: External send, public post, payment, deletion

### Approval Decision:
- LOW → Auto-execute allowed
- MEDIUM → Context-dependent (check other dimensions)
- HIGH → Require approval

### Action Keywords by Risk:
**LOW (Reversible)**:
- draft, create, save, update, edit, read, analyze, summarize

**MEDIUM (Semi-reversible)**:
- email internal, message team, notify internally

**HIGH (Irreversible)**:
- send external, post, publish, pay, transfer, delete, remove, cancel subscription

## Dimension 4: Policy Compliance

### Assessment Questions:
1. Does Company_Handbook.md have rules about this action?
2. Are there spending limits?
3. Are there communication protocols?
4. Is this a forbidden action?

### Risk Levels:
- **LOW**: Compliant with all policies
- **MEDIUM**: Edge case not explicitly covered
- **HIGH**: Violates explicit policy OR ambiguous gray area

### Approval Decision:
- LOW → Auto-execute allowed
- MEDIUM → Require approval (fail-safe)
- HIGH → Require approval

### Common Policy Areas:
1. **Spending Limits**: Check "Budget & Spending" section
2. **Vendor Approval**: Check "Approved Vendors" list
3. **Communication Protocol**: Check "External Communications" rules
4. **Brand Guidelines**: Check for social media posting rules
5. **Data Handling**: Check for data deletion/export policies

## Combined Decision Matrix

| Financial | Communication | Irreversibility | Policy | → Decision |
|-----------|---------------|-----------------|--------|------------|
| LOW       | LOW           | LOW             | LOW    | ✅ AUTO    |
| MEDIUM    | ANY           | ANY             | ANY    | ⏸️ APPROVAL|
| HIGH      | ANY           | ANY             | ANY    | ⏸️ APPROVAL|
| ANY       | MEDIUM        | ANY             | ANY    | ⏸️ APPROVAL|
| ANY       | HIGH          | ANY             | ANY    | ⏸️ APPROVAL|
| ANY       | ANY           | HIGH            | ANY    | ⏸️ APPROVAL|
| ANY       | ANY           | ANY             | MEDIUM | ⏸️ APPROVAL|
| ANY       | ANY           | ANY             | HIGH   | ⏸️ APPROVAL|

**Rule**: If ANY dimension is MEDIUM or HIGH → Require Approval

## Edge Cases & Ambiguity Handling

### Case 1: Missing Context Files
**Scenario**: Company_Handbook.md doesn't exist
**Decision**: Treat all actions as HIGH risk → Require approval for everything
**Reasoning**: Fail-safe approach without decision rules

### Case 2: Unclear Recipient
**Scenario**: Email to "accounting@clientdomain.com" - Is this existing client?
**Decision**: If domain matches known client in Business_Goals.md → LOW, else MEDIUM
**Reasoning**: Domain-level matching reduces false positives

### Case 3: Ambiguous Amount
**Scenario**: "Pay subscription" with no explicit amount
**Decision**: Check Business_Goals.md for known subscription, else → HIGH risk
**Reasoning**: Unknown amounts default to requiring approval

### Case 4: Internal vs External Ambiguity
**Scenario**: Email to personal email of team member (not company domain)
**Decision**: If person listed in Team Members section → LOW, else MEDIUM
**Reasoning**: Person identity matters more than email domain for team

### Case 5: Recurring Payment Changes
**Scenario**: Existing $50 subscription increases to $75
**Decision**: Crosses threshold boundary → MEDIUM (require approval)
**Reasoning**: Price changes to recurring items deserve review

## Confidence Scoring

When making decisions, calculate a confidence score:

```python
confidence = 100

# Reduce confidence for ambiguities:
if recipient_unclear: confidence -= 20
if amount_not_explicit: confidence -= 15
if policy_not_found: confidence -= 25
if context_file_missing: confidence -= 30

if confidence < 70:
    decision = "REQUIRE_APPROVAL"
    reason = "Low confidence due to ambiguity"
```

**Threshold**: If confidence < 70% → Default to requiring approval

## Logging Decision Reasoning

Every decision should log:
```markdown
**Risk Assessment:**
- Financial: [LOW/MEDIUM/HIGH] - [reasoning]
- Communication: [LOW/MEDIUM/HIGH] - [reasoning]
- Irreversibility: [LOW/MEDIUM/HIGH] - [reasoning]
- Policy: [LOW/MEDIUM/HIGH] - [reasoning]
- **Confidence**: [0-100]%
- **Decision**: [AUTO-EXECUTE / REQUIRE-APPROVAL]
- **Key Factor**: [Primary reason for decision]
```

This ensures auditability and helps improve the decision logic over time.
