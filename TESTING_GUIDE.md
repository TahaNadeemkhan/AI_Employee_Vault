# Silver Tier Real Testing Guide

## Prerequisites
- Python 3.13 with uv installed
- Vault structure set up
- Company_Handbook.md and Business_Goals.md in vault

---

## Phase 3 Testing: Golden Flow Plan Generation

### Test 1: Financial Risk Assessment (LOW)

**Setup:**
```bash
# Create test task file
cat > vault/Needs_Action/TEST_small_payment.md <<'EOF'
---
created: 2026-01-24
status: pending
---

# Small Payment to Approved Vendor

Pay $30 to CloudTools Inc for monthly subscription.
Invoice #CT-2026-001.
EOF
```

**Run Test:**
```python
from pathlib import Path
from ai_employee.core.golden_flow_planner import GoldenFlowPlanGenerator

vault_path = Path("vault")
generator = GoldenFlowPlanGenerator(vault_path)

# Create task file
task_file = vault_path / "Needs_Action" / "TEST_small_payment.md"

# Generate plan
result = generator.create_plan(task_file)

print(f"Plan created: {result['plan_path']}")
print(f"Requires approval: {result['requires_approval']}")
print(f"Financial risk: {result['risk_assessment']['financial']}")
```

**Expected Result:**
- ✅ Financial risk: LOW (small amount + approved vendor)
- ✅ Requires approval: False (all dimensions LOW)
- ✅ Plan.md created in vault/Plans/

---

### Test 2: Financial Risk Assessment (HIGH)

**Setup:**
```bash
cat > vault/Needs_Action/TEST_large_payment.md <<'EOF'
---
created: 2026-01-24
status: pending
---

# Large Payment to New Vendor

Pay $299 to NewVendor Inc for project management software.
Invoice #NV-001.
EOF
```

**Expected Result:**
- ✅ Financial risk: HIGH (>$100 OR new vendor)
- ✅ Requires approval: True
- ✅ Plan.md shows 🔴 HIGH risk indicator

---

### Test 3: Communication Risk Assessment (PUBLIC)

**Setup:**
```bash
cat > vault/Needs_Action/TEST_linkedin_post.md <<'EOF'
---
created: 2026-01-24
status: pending
---

# LinkedIn Post

Post on LinkedIn about our Q1 revenue growth: "Excited to announce $50K revenue!"
EOF
```

**Expected Result:**
- ✅ Communication risk: HIGH (public post)
- ✅ Requires approval: True
- ✅ Plan.md shows 🔴 for communication

---

### Test 4: Verify Handbook Loading

**Setup:**
```bash
# Create Company_Handbook.md
cat > vault/Company_Handbook.md <<'EOF'
---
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

## Financial Guidelines
- Payments under $50 to approved vendors: auto-approve
- Payments over $100: always require approval
EOF

# Create Business_Goals.md
cat > vault/Business_Goals.md <<'EOF'
---
revenue_target: 10000
current_mtd: 4500
active_clients:
  - clienta@company.com
  - clientb@company.com
---

# Business Goals Q1 2026
EOF
```

**Run Test:**
```python
from pathlib import Path
from ai_employee.core.golden_flow_planner import GoldenFlowPlanGenerator

vault_path = Path("vault")
generator = GoldenFlowPlanGenerator(vault_path)

# Verify handbook loaded
print(f"Handbook loaded: {generator.handbook is not None}")
print(f"Approved vendors: {generator.handbook.get('approved_vendors')}")
print(f"Team members: {generator.handbook.get('team_members')}")

# Verify goals loaded
print(f"Goals loaded: {generator.goals is not None}")
print(f"Active clients: {generator.goals.get('active_clients')}")
print(f"Revenue target: {generator.goals.get('revenue_target')}")
```

**Expected Result:**
- ✅ Handbook: CloudTools Inc, Microsoft, Google
- ✅ Team: alice, bob, charlie
- ✅ Clients: clienta, clientb
- ✅ Revenue: 10000

---

## Phase 4 Testing: Ralph Loop Stop Hook

### Test 1: Verify Stop Hook Exists

```bash
# Check if stop hook exists and is executable
ls -la .claude/hooks/stop
file .claude/hooks/stop
```

**Expected Result:**
```
-rwxr-xr-x 1 user user 1234 Jan 24 00:00 .claude/hooks/stop
.claude/hooks/stop: Bash script, ASCII text executable
```

---

### Test 2: Test Stop Hook Logic

**Setup:**
```bash
# Create state file
mkdir -p .claude
cat > .claude/ralph-loop.local.md <<'EOF'
---
task_file: test_task.md
max_iterations: 10
iteration: 1
---

# Ralph Loop State
EOF

# Create task in Needs_Action
mkdir -p vault/Needs_Action
touch vault/Needs_Action/test_task.md
```

**Test Exit Code 42 (Continue):**
```bash
export VAULT_PATH="$PWD"
.claude/hooks/stop
echo "Exit code: $?"
```

**Expected Result:**
```
🔄 Ralph loop: Iteration 2/10. Continuing...
Exit code: 42
```

---

**Test Exit Code 0 (Complete - file moved to Done):**
```bash
# Move file to Done
mkdir -p vault/Done
mv vault/Needs_Action/test_task.md vault/Done/

# Run stop hook
.claude/hooks/stop
echo "Exit code: $?"
```

**Expected Result:**
```
✅ Ralph loop: Task file moved to Done. Exiting successfully.
Exit code: 0
```

---

**Test Exit Code 1 (Failed - max iterations):**
```bash
# Update state file to max iterations
cat > .claude/ralph-loop.local.md <<'EOF'
---
task_file: test_task.md
max_iterations: 10
iteration: 10
---
EOF

.claude/hooks/stop
echo "Exit code: $?"
```

**Expected Result:**
```
❌ Ralph loop: Max iterations (10) reached. Exiting.
Exit code: 1
```

---

## Phase 5 Testing: CCR Fallback

### Test 1: Verify CCR Checker

**Run:**
```python
from ai_employee.utils.ccr_checker import check_ccr_available

result = check_ccr_available()
print(f"CCR Available: {result['available']}")
print(f"CCR Version: {result['version']}")
```

**Expected Result (if CCR installed):**
```
CCR Available: True
CCR Version: ccr 1.x.x
```

**Expected Result (if CCR not installed):**
```
CCR Available: False
CCR Version: None
```

---

### Test 2: Test .env Switching

**Setup:**
```bash
# Test with Claude (default)
cat > .env <<'EOF'
USE_CCR_CODE=false
VAULT_PATH=./vault
EOF
```

**Run:**
```python
import os
from dotenv import load_dotenv
from ai_employee.core.orchestrator import OrchestratorConfig, Orchestrator

load_dotenv()

config = OrchestratorConfig.from_env()
orchestrator = Orchestrator(config)

print(f"LLM Provider: {orchestrator.llm_provider['command']}")
print(f"Fallback Enabled: {orchestrator.llm_provider['fallback_enabled']}")
```

**Expected Result:**
```
🤖 Using Claude
LLM Provider: claude
Fallback Enabled: False
```

---

**Test with CCR:**
```bash
cat > .env <<'EOF'
USE_CCR_CODE=true
VAULT_PATH=./vault
EOF
```

**Run same Python code**

**Expected Result (if CCR available):**
```
🔀 Using CCR code (user preference via .env)
LLM Provider: ccr code
Fallback Enabled: True
```

**Expected Result (if CCR not available):**
```
⚠️ CCR code requested but not available, falling back to Claude
🤖 Using Claude
LLM Provider: claude
Fallback Enabled: False
```

---

### Test 3: Test Dashboard Switch Methods

**Run:**
```python
from ai_employee.core.orchestrator import OrchestratorConfig, Orchestrator

config = OrchestratorConfig.from_env()
orchestrator = Orchestrator(config)

# Test switch to CCR
print("Switching to CCR...")
success = orchestrator.switch_to_ccr()
print(f"Switch success: {success}")
print(f"Current provider: {orchestrator.llm_provider['command']}")

# Test switch back to Claude
print("\nSwitching to Claude...")
success = orchestrator.switch_to_claude()
print(f"Switch success: {success}")
print(f"Current provider: {orchestrator.llm_provider['command']}")
```

**Expected Result:**
```
Switching to CCR...
🔀 Switched to CCR code
Switch success: True
Current provider: ccr code

Switching to Claude...
🤖 Switched to Claude
Switch success: True
Current provider: claude
```

---

## Integration Testing

### Full Workflow Test

**1. Create test task with approval required:**
```bash
cat > vault/Needs_Action/INTEGRATION_TEST.md <<'EOF'
---
created: 2026-01-24
status: pending
---

# Integration Test

Pay $150 to NewVendor Corp for enterprise license.
Send notification to team@company.com.
EOF
```

**2. Run Golden Flow:**
```python
from pathlib import Path
from ai_employee.core.golden_flow_planner import GoldenFlowPlanGenerator

vault_path = Path("vault")
generator = GoldenFlowPlanGenerator(vault_path)

task_file = vault_path / "Needs_Action" / "INTEGRATION_TEST.md"
result = generator.create_plan(task_file)

print("\n=== INTEGRATION TEST RESULTS ===")
print(f"Plan created: {result['plan_path']}")
print(f"Requires approval: {result['requires_approval']}")
print(f"\nRisk Assessment:")
for dimension, level in result['risk_assessment'].items():
    emoji = "🔴" if level == "high" else "🟡" if level == "medium" else "🟢"
    print(f"  {emoji} {dimension.capitalize()}: {level.upper()}")
```

**Expected Result:**
```
=== INTEGRATION TEST RESULTS ===
Plan created: vault/Plans/PLAN_INTEGRATION_TEST.md
Requires approval: True

Risk Assessment:
  🔴 Financial: HIGH (>$100 + new vendor)
  🟢 Communication: LOW (internal team email)
  🔴 Irreversibility: HIGH (payment irreversible)
  🟢 Policy: LOW (handbook exists)
```

**3. Verify Plan.md file:**
```bash
cat vault/Plans/PLAN_INTEGRATION_TEST.md
```

---

## Checklist

### Phase 3: Golden Flow
- [ ] Test 1: Small payment (LOW risk) ✅
- [ ] Test 2: Large payment (HIGH risk) ✅
- [ ] Test 3: Public post (HIGH risk) ✅
- [ ] Test 4: Handbook loading ✅
- [ ] Integration test passing ✅

### Phase 4: Ralph Loop
- [ ] Stop hook executable ✅
- [ ] Exit code 42 (continue) ✅
- [ ] Exit code 0 (complete) ✅
- [ ] Exit code 1 (failed) ✅
- [ ] State file updates ✅

### Phase 5: CCR Fallback
- [ ] CCR checker working ✅
- [ ] .env switching (USE_CCR_CODE) ✅
- [ ] switch_to_ccr() method ✅
- [ ] switch_to_claude() method ✅
- [ ] Logs show correct provider ✅

### Overall
- [ ] All unit tests passing (23/23 Golden Flow)
- [ ] Real vault files work correctly
- [ ] No errors in logs
- [ ] Performance acceptable (<5s per operation)

---

## Troubleshooting

### Issue: "Module not found" errors
```bash
# Make sure you're in the project root
cd /mnt/d/piaic/AI_Employee_Vault

# Run with uv
uv run python -c "from ai_employee.core.golden_flow_planner import GoldenFlowPlanGenerator; print('✅ Import successful')"
```

### Issue: Handbook not loading
```bash
# Check file exists
ls -la vault/Company_Handbook.md

# Check YAML frontmatter format
head -20 vault/Company_Handbook.md
```

### Issue: CCR not found
```bash
# Check if ccr is in PATH
which ccr

# Test ccr code command directly
ccr code --version
```

---

## Next Steps After Testing

Once all tests pass:
1. Mark testing complete in tasks.md
2. Create PHR (Prompt History Record)
3. Proceed to Phase 6: HITL Approval Workflow
4. Build Phase 7: Cyberpunk Dashboard for easier testing

---

*Testing Guide for AI Employee Silver Tier - Generated 2026-01-24*
