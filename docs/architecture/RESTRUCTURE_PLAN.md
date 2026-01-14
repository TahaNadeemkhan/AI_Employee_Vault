# 🏗️ Codebase Restructuring Plan

**From:** Messy root-level files
**To:** Enterprise-grade professional structure

---

## 📁 New Professional Structure

```
AI_Employee_Vault/
│
├── 📦 src/ai_employee/              # Main application package
│   ├── __init__.py
│   │
│   ├── 🎯 core/                     # Core orchestration & management
│   │   ├── __init__.py
│   │   ├── orchestrator.py          # Main orchestrator (829 lines)
│   │   ├── base_watcher.py          # Abstract watcher pattern
│   │   ├── folder_manager.py        # File & folder operations
│   │   ├── action_analyzer.py       # Sensitive action detection
│   │   ├── plan_generator.py        # Plan.md generation
│   │   ├── approval_handler.py      # HITL approval workflow
│   │   ├── skill_invoker.py         # Agent Skills integration
│   │   └── claude_executor.py       # Claude CLI execution
│   │
│   ├── 👁️ watchers/                 # Input watchers (data ingestion)
│   │   ├── __init__.py
│   │   ├── gmail_watcher.py         # Gmail monitoring
│   │   ├── whatsapp_watcher.py      # WhatsApp Web monitoring
│   │   └── filesystem_watcher.py    # Local file monitoring
│   │
│   ├── 🔗 integrations/             # External service integrations
│   │   ├── __init__.py
│   │   │
│   │   ├── linkedin/                # LinkedIn integration
│   │   │   ├── __init__.py
│   │   │   ├── api_client.py        # LinkedIn API wrapper
│   │   │   ├── post_generator.py    # Post content generation
│   │   │   ├── poster.py            # Main poster class
│   │   │   └── scheduler.py         # Weekly scheduler
│   │   │
│   │   └── mcp/                     # Model Context Protocol servers
│   │       ├── __init__.py
│   │       ├── email_server.py      # Email MCP server
│   │       └── README.md            # MCP documentation
│   │
│   ├── 🛠️ utils/                    # Shared utilities
│   │   ├── __init__.py
│   │   ├── config.py                # Configuration management
│   │   ├── logging_setup.py         # Logging configuration
│   │   └── validators.py            # Input validation
│   │
│   └── 📊 models/                   # Data models & schemas
│       ├── __init__.py
│       ├── config_models.py         # Configuration dataclasses
│       └── task_models.py           # Task representation
│
├── 🧪 tests/                        # Test suite
│   ├── __init__.py
│   ├── unit/                        # Unit tests
│   │   ├── test_orchestrator.py
│   │   ├── test_watchers.py
│   │   └── test_linkedin.py
│   ├── integration/                 # Integration tests
│   │   ├── test_full_workflow.py
│   │   └── test_hitl_approval.py
│   ├── fixtures/                    # Test data
│   │   └── sample_emails.md
│   └── conftest.py                  # Pytest configuration
│
├── 📚 docs/                         # Documentation
│   ├── README.md                    # Main documentation
│   │
│   ├── guides/                      # User guides
│   │   ├── QUICK_START.md
│   │   ├── TESTING_GUIDE.md
│   │   ├── DEPLOYMENT_GUIDE.md
│   │   └── LINKEDIN_INTEGRATION.md
│   │
│   ├── architecture/                # Architecture documentation
│   │   ├── OVERVIEW.md
│   │   ├── SILVER_TIER_REVIEW.md
│   │   ├── SILVER_TIER_IMPLEMENTATION.md
│   │   ├── SILVER_TIER_COMPLETE.md
│   │   └── DESIGN_DECISIONS.md
│   │
│   ├── api/                         # API documentation
│   │   ├── linkedin_api.md
│   │   └── mcp_protocol.md
│   │
│   └── assets/                      # Images, diagrams, etc.
│       ├── architecture_diagram.png
│       └── workflow_diagram.png
│
├── ⚙️ config/                       # Configuration files
│   ├── .env.example                 # Environment variables template
│   ├── ecosystem.config.js          # PM2 configuration
│   └── settings.yaml                # Application settings
│
├── 🔧 scripts/                      # Utility scripts
│   ├── setup/                       # Setup scripts
│   │   ├── setup_cron.sh
│   │   ├── setup_task_scheduler.ps1
│   │   └── install_dependencies.sh
│   │
│   ├── deployment/                  # Deployment scripts
│   │   ├── deploy_production.sh
│   │   └── deploy_staging.sh
│   │
│   └── maintenance/                 # Maintenance scripts
│       ├── backup_vault.sh
│       └── clean_logs.sh
│
├── 🗄️ vault/                        # Obsidian vault (data storage)
│   ├── Inbox/                       # Incoming items
│   ├── Needs_Action/                # Tasks to process
│   ├── Pending_Approval/            # Awaiting HITL approval
│   ├── Approved/                    # Approved for execution
│   ├── Done/                        # Completed tasks
│   ├── Plans/                       # Generated plans
│   ├── Logs/                        # System logs
│   ├── LinkedIn_Drafts/             # Draft posts
│   ├── Business_Goals.md            # Business objectives
│   ├── Company_Handbook.md          # Company policies
│   └── dashboard.md                 # Dashboard view
│
├── 🎨 .claude/                      # Claude Code skills
│   └── skills/
│       ├── ceo-briefing/
│       ├── linkedin-poster/
│       ├── mcp-tool-writer/
│       └── process-tasks/
│
├── 📝 .obsidian/                    # Obsidian configuration
│   ├── app.json
│   ├── workspace.json
│   └── themes/
│
├── 📋 .gitignore                    # Git ignore rules
├── 📦 pyproject.toml                # Project configuration & dependencies
├── 🔒 uv.lock                       # Dependency lock file
├── 📖 README.md                     # Project README (symlink to docs/README.md)
├── 📜 LICENSE                       # License file
└── 🔧 CONTRIBUTING.md               # Contribution guidelines

```

---

## 🎯 Benefits of New Structure

### 1. **Separation of Concerns**
- Core logic in `src/ai_employee/core/`
- Watchers isolated in `src/ai_employee/watchers/`
- Integrations in `src/ai_employee/integrations/`

### 2. **Testability**
- Dedicated `tests/` directory
- Unit tests separate from integration tests
- Easy to mock and test components

### 3. **Scalability**
- Easy to add new watchers
- Simple to add new integrations (Twitter, Slack, etc.)
- Clear place for new features

### 4. **Professional Standards**
- Follows Python package best practices
- Similar to projects like FastAPI, Django, Flask
- Easy for new developers to understand

### 5. **Documentation Organization**
- User guides separate from architecture docs
- Easy to find specific documentation
- Clear hierarchy

### 6. **Clear Data Separation**
- `vault/` contains all Obsidian data
- `config/` contains all configuration
- `scripts/` contains all automation

---

## 🔄 Migration Strategy

### Phase 1: Create Directory Structure ✅
```bash
mkdir -p src/ai_employee/{core,watchers,integrations/{linkedin,mcp},utils,models}
mkdir -p tests/{unit,integration,fixtures}
mkdir -p docs/{guides,architecture,api,assets}
mkdir -p config scripts/{setup,deployment,maintenance}
mkdir -p vault
```

### Phase 2: Move & Refactor Core Components
1. Split `orchestrator.py` into logical modules:
   - `core/orchestrator.py` - Main orchestrator
   - `core/action_analyzer.py` - Extract ActionAnalyzer class
   - `core/plan_generator.py` - Extract PlanGenerator class
   - `core/approval_handler.py` - Extract ApprovalHandler class
   - `core/skill_invoker.py` - Extract SkillInvoker class

2. Move watchers:
   - `base_watcher.py` → `core/base_watcher.py`
   - `gmail_watcher.py` → `watchers/gmail_watcher.py`
   - `whatsapp_watcher.py` → `watchers/whatsapp_watcher.py`
   - `filesystem_watcher.py` → `watchers/filesystem_watcher.py`

### Phase 3: Move Integrations
1. LinkedIn integration:
   - Split `linkedin_poster.py` into:
     - `integrations/linkedin/api_client.py` - LinkedInAPIClient
     - `integrations/linkedin/post_generator.py` - LinkedInPostGenerator
     - `integrations/linkedin/poster.py` - LinkedInPoster main class
   - Move `linkedin_scheduler.py` → `integrations/linkedin/scheduler.py`

2. MCP servers:
   - Move `mcp_servers/` → `integrations/mcp/`

### Phase 4: Organize Documentation
```bash
mv README.md docs/
mv QUICK_START.md docs/guides/
mv TESTING_GUIDE.md docs/guides/
mv LINKEDIN_INTEGRATION.md docs/guides/
mv SILVER_TIER_*.md docs/architecture/
ln -s docs/README.md README.md  # Symlink for root
```

### Phase 5: Move Configuration & Scripts
```bash
cp .env .env.example
mv .env.example config/
mv ecosystem.config.js config/
mv setup_cron.sh scripts/setup/
mv setup_task_scheduler.ps1 scripts/setup/
```

### Phase 6: Move Vault Data
```bash
mv Done/ vault/
mv Plans/ vault/
mv Logs/ vault/
mv Business_Goals.md vault/
mv Company_Handbook.md vault/
mv dashboard.md vault/
# Create missing folders
mkdir -p vault/{Inbox,Needs_Action,Pending_Approval,Approved,LinkedIn_Drafts}
```

### Phase 7: Create Package Structure
1. Create all `__init__.py` files
2. Export main classes from each package
3. Update import paths throughout codebase

### Phase 8: Update Configuration
1. Update `pyproject.toml` for new package structure
2. Update paths in `ecosystem.config.js`
3. Update `.gitignore` for new structure
4. Update environment variables

### Phase 9: Testing & Verification
1. Run unit tests
2. Run integration tests
3. Test orchestrator manually
4. Verify all watchers work
5. Test LinkedIn integration

---

## 📊 Import Path Changes

### Before (Current - Messy)
```python
from orchestrator import Orchestrator
from gmail_watcher import GmailWatcher
from linkedin_poster import LinkedInPoster
```

### After (Professional)
```python
from ai_employee.core import Orchestrator
from ai_employee.watchers import GmailWatcher
from ai_employee.integrations.linkedin import LinkedInPoster
```

---

## 🚀 Entry Points

### Main Application
```python
# src/ai_employee/__main__.py
from ai_employee.core import Orchestrator

if __name__ == "__main__":
    orchestrator = Orchestrator.from_env()
    orchestrator.run()
```

### Run as module
```bash
python -m ai_employee         # Run orchestrator
python -m ai_employee.watchers.gmail     # Run Gmail watcher
python -m ai_employee.integrations.linkedin.scheduler  # Run LinkedIn scheduler
```

---

## ⚠️ Breaking Changes

1. All import paths will change
2. Configuration file paths will change
3. Vault paths will change (moved to `vault/`)
4. Script execution paths will change

---

## ✅ Success Criteria

1. ✅ All tests pass
2. ✅ Orchestrator runs successfully
3. ✅ All watchers work
4. ✅ LinkedIn integration functional
5. ✅ Documentation accessible
6. ✅ No hardcoded paths
7. ✅ Clean git history (single refactor commit)

---

**Ready to execute this restructuring?**

This will transform your codebase from a messy prototype to an enterprise-grade, professional project! 🚀
