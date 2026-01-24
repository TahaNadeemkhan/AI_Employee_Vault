---
name: process-tasks
description: Intelligently triage tasks from Needs_Action using context-aware decision making. Read files, understand context from Company_Handbook.md and Business_Goals.md, then either auto-execute safe actions or create comprehensive approval requests for sensitive operations. Primary entry point for all task processing.
user-invocable: true
---

# Process Tasks - Agent-First Triage (Silver Tier)

Implement the "Golden Flow" where the agent makes intelligent decisions based on context, not brittle regex patterns.

## Core Philosophy

**Agent as Decision Maker:**
1. Agent reads the file (not regex scanners)
2. Agent understands context (checks handbook, goals, history)
3. Agent decides if sensitive (contextual risk assessment)
4. Agent creates approval draft (proactive, comprehensive)
5. Agent executes approved plans (from /Approved folder)

**Critical**: This eliminates ActionAnalyzer regex patterns. Intelligence over pattern matching.

## Instructions

### Step 1: Discover Files to Process

Use Glob tool to find files in two locations:

**Primary**: New tasks in Needs_Action
```
pattern: "Needs_Action/*.md"
```

**Secondary**: Approved actions ready to execute
```
pattern: "Approved/APPROVAL_*.md"
```

Process in priority order: Approved actions first (user is waiting), then new tasks.

### Step 2: Intelligent Triage (For Each File in Needs_Action)

For each new task file, perform context-aware analysis:

#### 2.1 Gather Context

Read these files to inform decision-making:
1. **The task file itself** - Full content
2. **Company_Handbook.md** - Decision rules, approved vendors, policies
3. **Business_Goals.md** - Current clients, revenue context, strategic focus

#### 2.2 Assess Sensitivity (Context-Aware Decision Matrix)

Ask these questions to determine if approval is needed:

**Financial Impact Assessment:**
- Does this involve spending money?
- Amount: <$50 (LOW) | $50-$100 (MEDIUM) | >$100 (HIGH)
- Recipient: Recurring vendor (SAFE) | New payee (REQUIRES APPROVAL)
- **Decision**: >$100 OR new payee = APPROVAL REQUIRED

**Communication Risk Assessment:**
- Who is the recipient/audience?
- Internal team member (SAFE) | Existing client (SAFE) | New contact (REQUIRES APPROVAL)
- Scope: Individual (SAFE) | Broadcast/Public (REQUIRES APPROVAL)
- **Decision**: New contact OR public = APPROVAL REQUIRED

**Irreversibility Assessment:**
- Can this action be undone?
- Draft, save, internal update (REVERSIBLE - SAFE)
- Send, post, pay, delete (IRREVERSIBLE - REQUIRES APPROVAL)
- **Decision**: Irreversible external action = APPROVAL REQUIRED

**Policy Compliance:**
- Check Company_Handbook.md for explicit rules
- Look for forbidden actions, spending limits, communication protocols
- **Decision**: Against policy = APPROVAL REQUIRED

#### 2.3 Decision Path A: Auto-Execute (Safe Actions)

**When ALL risk factors are LOW:**
- Financial: <$50 to recurring vendor
- Communication: To known/internal contacts
- Reversibility: Action can be undone
- Policy: Compliant with handbook

**Then execute immediately:**

1. **Perform the action** using appropriate tools (Email MCP, Write, etc.)
2. **Create audit log** in `/Logs/YYYY-MM-DD.md`:
   ```markdown
   ## HH:MM:SS - Auto-Executed Task
   **File:** filename.md
   **Action Type:** [email_reply/draft_creation/internal_update]
   **Risk Assessment:** All factors LOW
   **Target:** [recipient/system]
   **Status:** ✅ Completed
   **Reasoning:** [1-sentence explanation why auto-executed]
   ```
3. **Move file to Done**: `mv Needs_Action/filename.md Done/filename.md`
4. **Update Dashboard.md** with activity entry

#### 2.4 Decision Path B: Require Approval (Sensitive Actions)

**When ANY risk factor is MEDIUM or HIGH:**
- Financial: >$100 OR new payee
- Communication: New contact OR public broadcast
- Irreversibility: Send/post/pay/delete
- Policy: Violates rules OR ambiguous edge case

**Then create comprehensive approval request:**

1. **Create approval file** in `/Pending_Approval/APPROVAL_[timestamp]_[original-filename].md`:

```markdown
---
type: approval_request
source_file: [original-filename]
created: [ISO timestamp YYYY-MM-DDTHH:MM:SSZ]
expires: [24 hours from created]
status: pending
action_type: [payment/email/social_post/deletion]
risk_level: [medium/high]
---

# Approval Required: [Brief Task Summary]

## Why This Needs Your Review

[2-3 sentences explaining specific risk factors that triggered approval:
- "This is a payment to a NEW vendor not in our approved list"
- "This email goes to a NEW contact outside our known clients"
- "This is a PUBLIC post that affects brand reputation"
- "Amount of $XXX exceeds our $100 auto-approval threshold"]

## Action Details

**Type:** [Payment/Email Sending/Social Media Post/File Deletion]
**Target/Recipient:** [Name/Email/Platform/Path]
**Amount:** [$XXX] (if financial transaction)
**Subject/Content Preview:** [Email subject/Post first 100 chars/Payment memo]

## Context from Company Records

[Include relevant information from Business_Goals.md or Company_Handbook.md:
- "Client A is listed in Business_Goals.md with $X revenue this quarter"
- "Last interaction with this contact was [date]"
- "This vendor is NOT in our approved vendor list"
- "Similar posts in the past received [engagement/feedback]"]

## Risk Indicators

- 🔴 **Financial Risk:** [HIGH: >$100 / MEDIUM: $50-100 / LOW: <$50]
- 🔴 **Communication Risk:** [HIGH: New/Public / MEDIUM: External / LOW: Internal]
- 🔴 **Irreversibility:** [HIGH: Cannot undo / LOW: Reversible]
- 🔴 **Policy Compliance:** [VIOLATES: XYZ rule / UNCLEAR: Edge case / COMPLIANT]

## Proposed Execution Plan

If you approve, the agent will:
- [ ] Step 1: [Specific action with tool/method]
- [ ] Step 2: [Specific action with tool/method]
- [ ] Step 3: [Verification and logging]

## Original Request (Full Content)

```
[Complete original file content]
```

---

## How to Respond

### ✅ To Approve
Move this file to the `/Approved/` folder:
```bash
mv "Pending_Approval/APPROVAL_[...].md" "Approved/"
```

### ❌ To Reject
Move this file to the `/Rejected/` folder:
```bash
mv "Pending_Approval/APPROVAL_[...].md" "Rejected/"
```

### ✏️ To Modify Then Approve
1. Edit this file directly
2. Add a new section: `## User Instructions`
3. Write your modifications/constraints
4. Move to `/Approved/`

---

*⏰ Auto-expires in 24 hours*
*🤖 Generated by AI Employee Process-Tasks Skill (Silver Tier)*
```

2. **Move source file** to prevent re-processing:
   ```bash
   mv "Needs_Action/[filename].md" "Pending_Approval/SOURCE_[filename].md"
   ```

3. **Log approval request** in `/Logs/YYYY-MM-DD.md`:
   ```markdown
   ## HH:MM:SS - Approval Requested
   **File:** [filename]
   **Risk Level:** [MEDIUM/HIGH]
   **Reason:** [Brief reason]
   **Approval File:** APPROVAL_[...].md
   **Status:** ⏸️ Awaiting Human Review
   ```

4. **Update Dashboard.md** to increment "Pending Approvals" count

### Step 3: Execute Approved Actions

For each file in `/Approved/APPROVAL_*.md`:

1. **Read approval file** to extract action plan
2. **Find source file** using `source_file` from YAML frontmatter:
   - Look in `/Pending_Approval/SOURCE_[source_file]`
3. **Check for user modifications**:
   - Look for `## User Instructions` section in approval file
   - If present, incorporate user's constraints/changes
4. **Execute the action** following the proposed execution plan
5. **Log execution** in `/Logs/YYYY-MM-DD.md`:
   ```markdown
   ## HH:MM:SS - Executed Approved Action
   **Approval File:** APPROVAL_[...].md
   **Original File:** [source_file]
   **Approved By:** Human (moved to /Approved at [timestamp])
   **Action Taken:** [Specific action performed]
   **Status:** ✅ Completed
   ```
6. **Move both files to Done**:
   ```bash
   mv "Approved/APPROVAL_[...].md" "Done/"
   mv "Pending_Approval/SOURCE_[source_file].md" "Done/"
   ```
7. **Update Dashboard.md**: Decrement "Pending Approvals", add to "Recent Activity"

### Step 4: Update Dashboard

After processing all files, update `/Dashboard.md`:

```markdown
- **Pending Tasks:** [count of files in Needs_Action]
- **Pending Approvals:** [count of APPROVAL_*.md in Pending_Approval]
- **Recent Activity:**
  - [YYYY-MM-DD HH:MM] Auto-executed: client_reply.md - Reply to Client A
  - [YYYY-MM-DD HH:MM] Approval requested: new_vendor_payment.md - $500 to CloudSaaS Inc
  - [YYYY-MM-DD HH:MM] Executed approved: linkedin_post.md - Q1 results announcement
- **Last Updated:** [ISO timestamp]
```

### Step 5: Report Results

Provide clear summary:
```
✅ Processing Complete

Auto-Executed: [count] tasks
  - [filename]: [brief summary]

Approval Requested: [count] tasks
  - [filename]: [risk reason]

Approved Actions Executed: [count] tasks
  - [filename]: [action taken]

📊 Dashboard updated
📝 Audit logs: Logs/YYYY-MM-DD.md
```

## Example Workflows

### Example 1: Auto-Execute (Low Risk)

**Scenario**: `email_client_a_status.md` in Needs_Action
```markdown
Reply to Client A (clienta@company.com) with project status update.
Project is on track for Jan 15 deadline.
```

**Analysis**:
- Financial: $0 (no payment) → LOW
- Communication: Client A is existing client in Business_Goals.md → SAFE
- Irreversibility: Email can be followed up → LOW RISK
- Policy: Standard client communication → COMPLIANT

**Action**: AUTO-EXECUTE
1. Draft email using context
2. Send via Email MCP
3. Log: "Auto-executed: Email to existing client Client A"
4. Move to Done

### Example 2: Approval Required (High Risk - New Vendor)

**Scenario**: `payment_cloudtools_subscription.md` in Needs_Action
```markdown
Pay $299/month to CloudTools Inc for new project management software.
Invoice #CT-2026-001, due Jan 30.
```

**Analysis**:
- Financial: $299 > $100 threshold → HIGH
- Communication: New vendor (not in approved list) → REQUIRES APPROVAL
- Irreversibility: Payment cannot be undone → HIGH RISK
- Policy: New vendor requires approval per handbook → REQUIRES APPROVAL

**Action**: CREATE APPROVAL REQUEST
1. Create comprehensive APPROVAL_20260123_143000_payment_cloudtools.md with:
   - Risk assessment: "NEW vendor, $299 exceeds threshold"
   - Context: "Not in approved vendor list from Company_Handbook.md"
   - Proposed plan: Verify vendor → Process payment → Update approved list
2. Move source to SOURCE_payment_cloudtools_subscription.md
3. Log approval request
4. Update dashboard: Pending Approvals +1

### Example 3: Approval Required (Public Visibility)

**Scenario**: `linkedin_revenue_announcement.md` in Needs_Action
```markdown
Post on LinkedIn: "Excited to announce we hit $50K revenue this quarter!
Thank you to our amazing clients."
```

**Analysis**:
- Financial: No payment → LOW
- Communication: PUBLIC post (all followers) → REQUIRES APPROVAL
- Irreversibility: Public post affects brand → HIGH RISK
- Policy: Social media requires approval → REQUIRES APPROVAL

**Action**: CREATE APPROVAL REQUEST
1. Create approval with draft post text
2. Risk note: "Public visibility, revenue disclosure, brand reputation"
3. Context from Business_Goals.md: Verify $50K figure is accurate
4. Wait for human review

## Error Handling

**File Read Failures:**
- Skip file, log error with filename
- Continue processing other files
- Report skipped files in summary

**Company_Handbook.md Missing:**
- Use conservative defaults (require approval for everything)
- Log warning about missing handbook
- Notify user to create handbook

**Move Operation Fails:**
- Keep file in source location
- Log detailed error
- Retry once after 1 second
- Report failure to user

**Ambiguous Risk Assessment:**
- Default to requiring approval (fail-safe)
- Document ambiguity in approval request
- Log: "Defaulted to approval due to ambiguity"

**Race Condition Prevention:**
- Always check file exists before moving
- Use try-except blocks around all file operations
- If file already moved, log as "Already processed" and continue

## Safety Rules

**Fail-Safe Principle**: When in doubt, require approval
- Ambiguous case → APPROVAL
- Missing context → APPROVAL
- Edge case not in handbook → APPROVAL

**File Integrity**:
- Never delete files, only move them
- Always verify source file exists before operations
- Log every file movement with timestamps
- Create logs BEFORE moving files (not after)

**Audit Trail**:
- Every action logged with reasoning
- Timestamps in ISO format
- Include risk assessment in logs
- Preserve original content in approval requests

## Tools Required

- **Glob**: Find files in Needs_Action, Approved
- **Read**: Read task files, Company_Handbook.md, Business_Goals.md, Dashboard.md
- **Write**: Create new approval requests, new log files
- **Edit**: Update Dashboard.md, append to existing logs
- **Bash**: Move files between folders

## Success Criteria

**Correctness**:
- Every file processed (executed OR approval requested)
- Risk assessment accurate based on context
- No files lost or duplicated
- No FileNotFoundError crashes

**Completeness**:
- Dashboard metrics accurate
- Audit logs comprehensive
- Approval requests contain all context needed for human decision
- Source files properly managed (moved to prevent re-processing)

**Usability**:
- Clear reasoning in logs
- Approval requests are actionable
- Summary report is informative