# Bronze Tier Test Plan - Real Testing Strategy

**Feature**: Bronze Tier - CLI-Agent Foundation
**Created**: 2026-01-19
**Testing Philosophy**: Unit tests with mocks + Integration tests with REAL credentials

## Testing Strategy Overview

### Layer 1: Unit Tests (Mocked - Fast)
- **Purpose**: Test logic without external dependencies
- **Speed**: Fast (~1 second per test)
- **When**: Run on every code change
- **Coverage Target**: 80%+

### Layer 2: Integration Tests (Real Credentials - Slow)
- **Purpose**: Verify actual Gmail/WhatsApp/MCP integration
- **Speed**: Slower (~10-30 seconds per test)
- **When**: Run before committing
- **Coverage**: All critical paths

### Layer 3: E2E Tests (Docker - Full System)
- **Purpose**: Verify complete workflow in production-like environment
- **Speed**: Slowest (~60+ seconds)
- **When**: Run before merging to main

---

## Phase 1: Unit Tests (Mocked Dependencies)

### Test Suite 1: Gmail Watcher (Perception Layer)

**File**: `tests/unit/watchers/test_gmail_watcher.py`

#### T-U001: Authentication Tests
```python
def test_gmail_watcher_loads_existing_token():
    """GIVEN existing token.pickle WHEN initializing THEN no OAuth flow"""
    # Mock: token.pickle exists and is valid
    # Assert: No browser opened, service initialized

def test_gmail_watcher_creates_new_token_when_missing():
    """GIVEN no token.pickle WHEN initializing THEN OAuth flow triggered"""
    # Mock: credentials.json exists
    # Assert: OAuth flow called, token.pickle created

def test_gmail_watcher_refreshes_expired_token():
    """GIVEN expired token WHEN initializing THEN token refreshed"""
    # Mock: Expired credentials
    # Assert: refresh() called, not full OAuth
```

#### T-U002: Email Fetching Tests (Perception Only)
```python
def test_check_for_updates_returns_all_unread():
    """GIVEN 5 unread emails WHEN check_for_updates() THEN returns all 5"""
    # Mock Gmail API: 5 unread messages
    # Assert: Returns list of 5 message objects
    # Assert: NO filtering (all emails returned)

def test_check_for_updates_handles_empty_inbox():
    """GIVEN no unread emails WHEN check_for_updates() THEN returns empty list"""
    # Mock Gmail API: 0 messages
    # Assert: Returns []

def test_check_for_updates_handles_api_error():
    """GIVEN Gmail API error WHEN check_for_updates() THEN logs error and returns []"""
    # Mock: API raises HttpError
    # Assert: Error logged, no crash
```

#### T-U003: File Creation Tests
```python
def test_create_action_file_writes_correct_format():
    """GIVEN email message WHEN create_action_file() THEN writes markdown with all metadata"""
    # Given: Mock message with from/subject/body
    # When: create_action_file(message)
    # Then:
    #   - File exists in /Needs_Action
    #   - Contains YAML frontmatter with type, message_id, from, subject, labels
    #   - Contains email body
    #   - NO business logic decisions (no "urgent" flags)

def test_create_action_file_handles_special_characters():
    """GIVEN email with special chars in subject WHEN creating file THEN filename sanitized"""
    # Given: Subject "Re: Invoice #123 / Payment"
    # Assert: Filename is safe (no / or : characters)

def test_watcher_idempotency_no_duplicate_files():
    """GIVEN email already processed WHEN running again THEN no duplicate file"""
    # Given: Message ID 12345 already in processed_ids
    # When: check_for_updates() runs again
    # Then: Message 12345 NOT returned
```

**Exit Criteria Phase 1**:
- [ ] All 9 unit tests pass
- [ ] Code coverage >80%
- [ ] Tests run in <5 seconds total

---

## Phase 2: Integration Tests (Real Gmail API)

### Test Suite 2: Real Gmail Integration

**File**: `tests/integration/test_gmail_real.py`

**Setup Requirements**:
1. Create test Gmail account (e.g., `ai-employee-test@gmail.com`)
2. Store credentials in `tests/integration/test_credentials.json`
3. Add to `.gitignore` immediately
4. Use Gmail filters to auto-label test emails

#### T-I001: Real Authentication Flow
```python
@pytest.mark.integration
def test_real_gmail_authentication():
    """Test actual OAuth flow with real credentials"""
    # Given: Real credentials.json in test folder
    # When: Initialize GmailWatcher
    # Then:
    #   - token.pickle created
    #   - No errors
    #   - Can list labels

def test_real_token_refresh_after_expiry():
    """Test token refresh with expired credentials"""
    # Given: Expired token.pickle
    # When: Initialize watcher
    # Then: Token auto-refreshed
```

#### T-I002: Real Email Detection
```python
@pytest.mark.integration
@pytest.mark.slow
def test_real_email_detection_unread():
    """
    REAL TEST: Send actual email to test account and verify detection

    MANUAL SETUP:
    1. Send email to ai-employee-test@gmail.com with subject "TEST_UNREAD"
    2. Mark as unread
    3. Run this test
    """
    watcher = GmailWatcher(vault_path='vault', credentials_path='tests/integration/test_credentials.json')

    # When: Fetch updates
    messages = watcher.check_for_updates()

    # Then: Should find the test email
    assert len(messages) > 0, "No unread emails found. Did you send test email?"

    test_msg = next((m for m in messages if 'TEST_UNREAD' in m['subject']), None)
    assert test_msg is not None, "Test email with subject TEST_UNREAD not found"

def test_real_email_creates_action_file():
    """
    REAL TEST: Verify watcher creates actual markdown file

    MANUAL SETUP:
    1. Send email to test account
    2. Run test
    3. Check vault/Needs_Action/ for file
    """
    watcher = GmailWatcher(vault_path='tests/tmp_vault', credentials_path='tests/integration/test_credentials.json')

    messages = watcher.check_for_updates()
    if len(messages) > 0:
        file_path = watcher.create_action_file(messages[0])

        # Assert: File exists
        assert file_path.exists()

        # Assert: Contains required metadata
        content = file_path.read_text()
        assert 'type: email' in content
        assert 'message_id:' in content
        assert 'from:' in content
```

**Exit Criteria Phase 2**:
- [ ] Can authenticate with real Gmail
- [ ] Can fetch real unread emails
- [ ] Creates actual markdown files in vault
- [ ] No sensitive data in git

---

## Phase 3: Skill Testing (Email Triage)

### Test Suite 3: Email Triage Skill

**File**: `tests/integration/test_email_triage_skill.py`

#### T-I003: Skill Invocation Test
```python
@pytest.mark.integration
def test_email_triage_skill_processes_file():
    """
    REAL TEST: Verify email-triage skill can process real email file

    SETUP:
    1. Create test email file in vault/Needs_Action/
    2. Run: claude --skill email-triage
    3. Verify: Plan.md created with urgency decision
    """
    # Create test email file
    test_file = Path('vault/Needs_Action/TEST_EMAIL_SKILL.md')
    test_file.write_text('''---
type: email
message_id: test_123
from: client@example.com
subject: URGENT: Invoice needed
labels: ['IMPORTANT', 'UNREAD']
---

## Email Body
Hi, we need the invoice for project Alpha ASAP. Can you send it today?
''')

    # Run Claude with email-triage skill
    # NOTE: This requires Claude Code to be authenticated
    result = subprocess.run([
        'claude',
        'Check vault/Needs_Action/ and process TEST_EMAIL_SKILL.md using email-triage logic'
    ], capture_output=True, text=True, timeout=60)

    # Assert: Plan created
    plan_files = list(Path('vault/Plans/').glob('PLAN_*.md'))
    assert len(plan_files) > 0, "No plan file created by skill"

    # Assert: Email file moved to Done (or In_Progress)
    assert not test_file.exists() or (Path('vault/In_Progress') / test_file.name).exists()
```

**Exit Criteria Phase 3**:
- [ ] Skill can read email markdown files
- [ ] Skill makes urgency decisions
- [ ] Skill creates Plan.md

---

## Phase 4: Ralph Loop Testing

### Test Suite 4: Ralph Wiggum Loop

**File**: `tests/integration/test_ralph_loop.py`

#### T-I004: Ralph Loop Execution Tests
```python
@pytest.mark.integration
@pytest.mark.slow
def test_ralph_loop_with_mock_mode():
    """Test ralph-loop.sh with MOCK_RALPH=true"""
    env = os.environ.copy()
    env['MOCK_RALPH'] = 'true'

    result = subprocess.run([
        'scripts/ralph-loop.sh',
        'Test prompt',
        'TASK_COMPLETE'
    ], env=env, capture_output=True, text=True, timeout=10)

    # Assert: Mock completed
    assert result.returncode == 0

def test_ralph_loop_provider_switching():
    """Test LLM_PROVIDER switching"""
    # Test Claude
    env = {'LLM_PROVIDER': 'claude', 'MOCK_RALPH': 'true'}
    result = subprocess.run(['scripts/ralph-loop.sh', 'test', 'DONE'],
                          env=env, capture_output=True, text=True)
    assert 'claude' in result.stdout.lower()

    # Test Gemini
    env = {'LLM_PROVIDER': 'gemini', 'MOCK_RALPH': 'true'}
    result = subprocess.run(['scripts/ralph-loop.sh', 'test', 'DONE'],
                          env=env, capture_output=True, text=True)
    assert 'gemini' in result.stdout.lower()

@pytest.mark.integration
@pytest.mark.slow
def test_ralph_loop_file_watching():
    """
    REAL TEST: Verify ralph loop exits when file is moved

    SETUP:
    1. Create test file in Needs_Action
    2. Start ralph loop watching that file
    3. Manually move file to Done (simulating skill completion)
    4. Verify loop exits successfully
    """
    test_file = Path('vault/Needs_Action/RALPH_TEST.md')
    test_file.write_text('Test task')

    # Start ralph loop in background
    proc = subprocess.Popen([
        'scripts/ralph-loop.sh',
        'Process this file',
        'TASK_COMPLETE',
        str(test_file)
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    # Wait 5 seconds, then move file
    time.sleep(5)
    done_file = Path('vault/Done/RALPH_TEST.md')
    test_file.rename(done_file)

    # Wait for loop to detect and exit
    proc.wait(timeout=10)

    # Assert: Loop exited successfully (return code 0)
    assert proc.returncode == 0
```

**Exit Criteria Phase 4**:
- [ ] Ralph loop runs with mock mode
- [ ] Provider switching works
- [ ] File watching detects completion

---

## Phase 5: Docker E2E Test (Full System)

### Test Suite 5: End-to-End Docker Workflow

**File**: `tests/integration/test_bronze_e2e.py`

#### T-I005: Complete Bronze Tier Workflow
```python
@pytest.mark.integration
@pytest.mark.slow
@pytest.mark.e2e
def test_bronze_tier_complete_workflow():
    """
    COMPLETE E2E TEST: Email → Watcher → Skill → Done

    MANUAL SETUP REQUIRED:
    1. Ensure docker-compose.yml has test credentials mounted
    2. Send test email to ai-employee-test@gmail.com
    3. Start Docker environment
    4. This test verifies the complete flow

    DURATION: ~2-3 minutes
    """

    # Step 1: Start Docker environment
    print("🐳 Starting Docker environment...")
    subprocess.run(['docker-compose', '-f', 'deploy/docker-compose.yml', 'up', '-d'], check=True)
    time.sleep(20)  # Wait for services to start

    try:
        # Step 2: Verify services are healthy
        result = subprocess.run(['docker', 'ps'], capture_output=True, text=True)
        assert 'ai-employee-bronze' in result.stdout

        # Step 3: Trigger watcher manually inside container
        print("📧 Triggering Gmail watcher...")
        subprocess.run([
            'docker', 'exec', 'ai-employee-bronze',
            'python3', 'services/watchers/gmail_watcher.py'
        ], check=True)

        # Step 4: Check if email file was created
        needs_action_files = list(Path('vault/Needs_Action/').glob('EMAIL_*.md'))
        assert len(needs_action_files) > 0, "No email files created by watcher"

        email_file = needs_action_files[0]
        print(f"✅ Email file created: {email_file}")

        # Step 5: Trigger Ralph loop with email-triage skill
        print("🤖 Running Ralph Loop with email-triage...")
        subprocess.run([
            'docker', 'exec', 'ai-employee-bronze',
            'bash', 'scripts/ralph-loop.sh',
            f'Process {email_file.name} using email-triage skill and move to Done',
            'TASK_COMPLETE',
            f'/app/vault/Needs_Action/{email_file.name}'
        ], timeout=120)

        # Step 6: Verify file moved to Done
        done_file = Path('vault/Done') / email_file.name
        assert done_file.exists() or not email_file.exists(), "File not moved to Done"

        # Step 7: Verify Plan.md created
        plan_files = list(Path('vault/Plans/').glob('PLAN_*.md'))
        assert len(plan_files) > 0, "No Plan.md created"

        print("✅ Complete E2E workflow successful!")

    finally:
        # Cleanup: Stop Docker
        print("🧹 Cleaning up Docker environment...")
        subprocess.run(['docker-compose', '-f', 'deploy/docker-compose.yml', 'down'])

@pytest.mark.integration
def test_docker_health_check():
    """Verify Docker container health"""
    subprocess.run(['docker-compose', 'up', '-d'], check=True)
    time.sleep(10)

    result = subprocess.run(['docker', 'exec', 'ai-employee-bronze', 'pm2', 'ping'],
                          capture_output=True)
    assert result.returncode == 0

    subprocess.run(['docker-compose', 'down'])
```

**Exit Criteria Phase 5**:
- [ ] Docker starts successfully
- [ ] Watcher runs inside container
- [ ] Complete email → skill → done flow works
- [ ] All files appear in correct folders

---

## Phase 6: Real Gmail Setup Guide

### Setting Up Test Gmail Account

**Step 1: Create Test Account**
1. Go to gmail.com
2. Create new account: `your-name-ai-test@gmail.com`
3. Enable "Allow less secure apps" (or use OAuth)

**Step 2: Enable Gmail API**
1. Go to https://console.cloud.google.com/
2. Create new project: "AI-Employee-Test"
3. Enable Gmail API
4. Create OAuth 2.0 credentials
5. Download as `tests/integration/test_credentials.json`

**Step 3: Add to .gitignore**
```bash
echo "tests/integration/test_credentials.json" >> .gitignore
echo "tests/integration/token.pickle" >> .gitignore
```

**Step 4: Initial Authentication**
```bash
cd tests/integration
python3 -c "from src.ai_employee.watchers.gmail_watcher import GmailWatcher; GmailWatcher('../../vault', 'test_credentials.json')"
# Browser will open for OAuth
# Complete authorization
# token.pickle will be created
```

---

## Test Execution Order

### Quick Test (Every Code Change)
```bash
# Run only unit tests (fast)
pytest tests/unit/ -v
# Expected time: <10 seconds
```

### Full Test (Before Commit)
```bash
# Run unit + integration tests
pytest tests/ -v --ignore=tests/integration/test_bronze_e2e.py
# Expected time: ~2 minutes
```

### Complete Test (Before Merge)
```bash
# Run everything including E2E
pytest tests/ -v
# Expected time: ~5 minutes
```

---

## Success Criteria Summary

### Bronze Tier is COMPLETE when:
- [ ] **All 9 unit tests pass** (mocked, fast)
- [ ] **Real Gmail authentication works** (manual test)
- [ ] **Real email detection works** (send test email → file created)
- [ ] **Email-triage skill processes file** (creates Plan.md)
- [ ] **Ralph loop completes task** (file moved to Done)
- [ ] **Docker E2E test passes** (full workflow in container)
- [ ] **No credentials in git** (verified with `git status`)

### Definition of Done
1. ✅ Code coverage >80%
2. ✅ All tests documented and passing
3. ✅ Real Gmail integration verified
4. ✅ Docker E2E workflow successful
5. ✅ `specs/004-bronze-tier/tasks.md` updated with ✅ marks
6. ✅ README.md has "How to Run Tests" section

---

## Next Actions

1. **Immediate**: Set up test Gmail account
2. **Day 1**: Write unit tests (Phase 1)
3. **Day 2**: Real Gmail integration tests (Phase 2)
4. **Day 3**: Ralph loop + Docker E2E (Phase 4-5)

**Estimated Total Time**: 2-3 days of focused work
