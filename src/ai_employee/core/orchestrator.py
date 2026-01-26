#!/usr/bin/env python3
"""
AI Employee Orchestrator - Enhanced with Silver Tier Features
- HITL Approval Workflow
- Plan.md Generation
- Agent Skills Integration
- MCP Server Support
- Gold Tier: Audit Logging & Loop Prevention
"""

import sys
import os
import time
import signal
import logging
import subprocess
import json
import re
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Tuple
from dataclasses import dataclass
from dotenv import load_dotenv
from ai_employee.utils.logging import JsonLogger
from ai_employee.core.ralph_loop import RalphLoopManager
from ai_employee.core.plan_generator import PlanGenerator
from ai_employee.core.golden_flow_planner import GoldenFlowPlanGenerator
from ai_employee.integrations.gmail_sender import GmailSender

# Load environment variables
load_dotenv()

# Import LinkedIn poster for API mode
try:
    from ai_employee.integrations.linkedin import LinkedInConfig, LinkedInPoster
    LINKEDIN_AVAILABLE = True
except ImportError:
    LINKEDIN_AVAILABLE = False


@dataclass
class OrchestratorConfig:
    """Configuration for the orchestrator."""
    vault_path: Path
    check_interval: int = 60
    log_level: str = "INFO"
    processing_mode: str = "bonsai"  # Default to Bonsai for safety
    claude_timeout: int = 600
    enable_hitl: bool = True
    enable_plans: bool = True
    enable_skills: bool = True

    @classmethod
    def from_env(cls) -> 'OrchestratorConfig':
        """Create config from environment variables."""
        current_file = Path(__file__).resolve()
        vault_path = Path(os.getenv('VAULT_PATH', current_file.parent))

        return cls(
            vault_path=vault_path,
            check_interval=int(os.getenv('CHECK_INTERVAL', '60')),
            log_level=os.getenv('LOG_LEVEL', 'INFO').upper(),
            processing_mode=os.getenv('PROCESSING_MODE', 'bonsai').lower(),
            claude_timeout=int(os.getenv('CLAUDE_TIMEOUT', '600')),
            enable_hitl=os.getenv('ENABLE_HITL', 'true').lower() == 'true',
            enable_plans=os.getenv('ENABLE_PLANS', 'true').lower() == 'true',
            enable_skills=os.getenv('ENABLE_SKILLS', 'true').lower() == 'true'
        )


class FolderManager:
    """Manages vault folders and file operations."""

    def __init__(self, vault_path: Path):
        self.vault_path = vault_path
        self.inbox = vault_path / "Inbox"
        self.needs_action = vault_path / "Needs_Action"
        self.plans = vault_path / "Plans"
        self.approved = vault_path / "Approved"
        self.pending_approval = vault_path / "Pending_Approval"
        self.rejected = vault_path / "Rejected"
        self.done = vault_path / "Done"
        self.logs = vault_path / "Logs"
        self.errors = vault_path / "errors"

    def ensure_all_exist(self):
        """Create all necessary folders."""
        for folder in [self.inbox, self.needs_action, self.plans, self.approved,
                      self.pending_approval, self.rejected, self.done, self.logs, self.errors]:
            folder.mkdir(parents=True, exist_ok=True)

    def get_markdown_files(self, folder: Path) -> List[Path]:
        """Get all markdown files in a folder."""
        return sorted(folder.glob("*.md"))

    def safe_move(self, file_path: Path, target_dir: Path) -> Path:
        """Move file safely, handling name conflicts."""
        target_path = target_dir / file_path.name

        if target_path.exists():
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            new_name = f"{file_path.stem}_{timestamp}{file_path.suffix}"
            target_path = target_dir / new_name

        file_path.rename(target_path)
        return target_path

    def read_file(self, file_path: Path) -> str:
        """Read file content."""
        try:
            return file_path.read_text(encoding='utf-8')
        except Exception:
            return ""


class ActionAnalyzer:
    """Analyzes actions to determine if they require approval."""

    # Sensitive keywords that require approval
    PAYMENT_KEYWORDS = ['payment', 'pay', 'transfer', 'money', 'invoice', 'bill', 'transaction']
    EMAIL_KEYWORDS = ['email', 'send email', 'reply', 'forward']
    SOCIAL_KEYWORDS = ['post', 'tweet', 'linkedin', 'facebook', 'instagram', 'social']
    DELETE_KEYWORDS = ['delete', 'remove', 'erase', 'clear']

    # Financial threshold (in any currency)
    FINANCIAL_THRESHOLD = 100

    @staticmethod
    def requires_approval(file_path: Path, content: str) -> Tuple[bool, str]:
        """
        Check if action requires human approval.

        Returns:
            Tuple[bool, str]: (requires_approval, reason)
        """
        content_lower = content.lower()
        filename_lower = file_path.name.lower()

        # Check for payment/financial actions
        if any(kw in content_lower or kw in filename_lower for kw in ActionAnalyzer.PAYMENT_KEYWORDS):
            # Check for amount
            amounts = re.findall(r'[\$₨£€¥]?\s*(\d+(?:,\d{3})*(?:\.\d{2})?)', content)
            if amounts:
                try:
                    amount = float(amounts[0].replace(',', ''))
                    if amount >= ActionAnalyzer.FINANCIAL_THRESHOLD:
                        return True, f"payment_high_amount (${amount:.2f})"
                except ValueError:
                    pass
            return True, "payment_action"

        # Check for email to new contacts
        if any(kw in content_lower for kw in ActionAnalyzer.EMAIL_KEYWORDS):
            if 'new contact' in content_lower or 'first time' in content_lower:
                return True, "email_new_contact"
            # Broader check: if email keyword exists OR send keyword exists, AND an email address is present
            if '@' in content and ('send' in content_lower or 'email' in content_lower):
                return True, "email_action"

        # Check for social media posts
        if any(kw in content_lower or kw in filename_lower for kw in ActionAnalyzer.SOCIAL_KEYWORDS):
            return True, "social_media_post"

        # Check for deletion actions
        if any(kw in content_lower for kw in ActionAnalyzer.DELETE_KEYWORDS):
            return True, "delete_action"

        return False, "no_approval_needed"


class ApprovalHandler:
    """Handles HITL approval workflow."""

    def __init__(self, folders: FolderManager, logger: logging.Logger):
        self.folders = folders
        self.logger = logger

    def create_approval_request(self, file_path: Path, content: str, reason: str) -> Path:
        """
        Create an approval request file.

        Args:
            file_path: Original file path
            content: File content
            reason: Reason for approval

        Returns:
            Path: Approval request file path
        """
        timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        approval_filename = f"APPROVAL_{timestamp}_{file_path.stem}.md"
        approval_path = self.folders.pending_approval / approval_filename

        approval_content = f"""---type: approval_request
source_file: {file_path.name}
created: {datetime.now().isoformat()}
expires: {(datetime.now()).replace(hour=23, minute=59).isoformat()}
status: pending
approval_reason: {reason}
---

# Approval Required: {file_path.stem}

## Action Type
{reason.replace('_', ' ').title()}

## Details
{self._extract_details(content, reason)}

## Original Request
```markdown
{content[:1000]}
```

---

## User Instructions (Optional)

**Add your specific instructions here before approving:**

Example instructions:
- [ ] Send copy to another recipient (specify email)
- [ ] Use specific tone or template
- [ ] Attach additional files
- [ ] Schedule for later (specify date/time)
- [ ] Modify amount or recipient
- [ ] Add follow-up task

**Your Instructions:**
<!--
Leave this section blank if no special instructions needed.
Claude will check this section and follow your guidance exactly.
-->


---

## Actions You Can Take

### ✅ To Approve

**Move this file to `/Approved` folder:**

```bash
mv "{approval_filename}" ../Approved/
```

This tells Claude to execute the task with standard workflow OR follow your instructions above.

### ❌ To Reject

**Move this file to `/Rejected` folder:**

```bash
mv "{approval_filename}" ../Rejected/
```

This tells Claude NOT to execute the task. Action will be cancelled.

### 🤔 To Request Clarification

**Move this file to `/Pending_Approval` folder:**

```bash
mv "{approval_filename}" ../Pending_Approval/
```

Then add your question at end of file:
```bash
echo "Need clarification about: [your question]" >> {approval_filename}
```
Claude will see your question and ask for clarification before proceeding.

---

## Notes
- This request expires at end of day (11:59 PM)
- Your custom instructions will be respected if provided
- Original task file: `SOURCE_{file_path.name}` now in Pending_Approval
- Claude will execute with audit trail in /Logs and update Dashboard

---

*Generated by AI Employee Orchestrator*
*HITL Approval Workflow (Silver Tier)*
"""


        approval_path.write_text(approval_content, encoding='utf-8')
        self.logger.info(f"📋 Created approval request: {approval_filename}")

        return approval_path

    def _extract_details(self, content: str, reason: str) -> str:
        """Extract relevant details based on reason."""
        if 'payment' in reason:
            # Try to extract amount and recipient
            amounts = re.findall(r'[\$₨£€¥]?\s*(\d+(?:,\d{3})*(?:\.\d{2})?)', content)
            emails = re.findall(r'[\w\.-]+@[\w\.-]+\.\w+', content)

            details = []
            if amounts:
                details.append(f"- **Amount**: {amounts[0]}")
            if emails:
                details.append(f"- **Recipient**: {emails[0]}")

            return '\n'.join(details) if details else "Payment action detected"

        elif 'email' in reason:
            emails = re.findall(r'[\w\.-]+@[\w\.-]+\.\w+', content)
            return f"- **To**: {emails[0] if emails else 'Unknown'}"

        elif 'social' in reason:
            return "Social media post content detected"

        return "Sensitive action detected"


class SkillInvoker:
    """Invokes Claude Code Agent Skills."""

    def __init__(self, config: OrchestratorConfig, logger: logging.Logger):
        self.config = config
        self.logger = logger
        # Try to find skills in project root (parent of vault) first, then inside vault
        self.skills_dir = config.vault_path.parent / ".claude" / "skills"
        if not self.skills_dir.exists():
            self.skills_dir = config.vault_path / ".claude" / "skills"

    def get_available_skills(self) -> List[str]:
        """Get list of available skills."""
        if not self.skills_dir.exists():
            return []

        skills = []
        for skill_dir in self.skills_dir.iterdir():
            if skill_dir.is_dir() and (skill_dir / "SKILL.md").exists():
                skills.append(skill_dir.name)

        return skills

    def invoke_skill(self, skill_name: str, prompt: str) -> bool:
        """
        Invoke a Claude Code skill using either Bonsai (free) or Claude (paid) mode.
        """
        try:
            mode = self.config.processing_mode
            mode_display = "Bonsai (Free)" if mode == "bonsai" else "Claude (Paid)"
            self.logger.info(f"🎯 Invoking skill via {mode_display}: /{skill_name}")

            full_command = f'/{skill_name} {prompt}'

            # Build command based on processing mode
            if mode == "bonsai":
                cmd = [
                    "bonsai", "start", "claude",
                    "--permission-mode", "acceptEdits", "--dangerously-skip-permissions",
                    full_command
                ]
            else:  # paid mode
                cmd = [
                    "claude",
                    "--model", "haiku",
                    "--permission-mode", "acceptEdits",
                    "--dangerously-skip-permissions",
                    full_command
                ]

            env = self._prepare_environment()

            result = subprocess.run(
                cmd,
                env=env,
                capture_output=True,
                text=True,
                timeout=self.config.claude_timeout
            )

            if result.returncode == 0:
                self.logger.info(f"✅ Skill /{skill_name} completed successfully")
                return True
            else:
                self.logger.error(f"❌ Skill /{skill_name} failed with code {result.returncode}")
                if result.stderr:
                    self.logger.error(f"   stderr: {result.stderr[:500]}")
                return False

        except Exception as e:
            self.logger.error(f"❌ Error invoking skill /{skill_name}: {e}")
            return False

    def _prepare_environment(self) -> dict:
        """Prepare environment variables."""
        env = os.environ.copy()

        if self.config.processing_mode == "bonsai":
            env['ANTHROPIC_BASE_URL'] = os.getenv('ANTHROPIC_BASE_URL', 'https://go.trybons.ai')
            token = os.getenv('ANTHROPIC_AUTH_TOKEN')
            if token:
                env['ANTHROPIC_AUTH_TOKEN'] = token
        else:
            env.pop('ANTHROPIC_BASE_URL', None)
            env.pop('ANTHROPIC_AUTH_TOKEN', None)

        return env


class ClaudeExecutor:
    """Handles Claude CLI execution with proper permissions."""

    def __init__(self, config: OrchestratorConfig, logger: logging.Logger):
        self.config = config
        self.logger = logger

    def _prepare_environment(self) -> dict:
        """Prepare environment variables based on processing mode."""
        env = os.environ.copy()

        if self.config.processing_mode == "bonsai":
            self.logger.info("🌲 Using Bonsai API (Free Tier)")
            env['ANTHROPIC_BASE_URL'] = os.getenv('ANTHROPIC_BASE_URL', 'https://go.trybons.ai')
            token = os.getenv('ANTHROPIC_AUTH_TOKEN')
            if token:
                env['ANTHROPIC_AUTH_TOKEN'] = token
        else:
            self.logger.info("💎 Using Official Claude API")
            env.pop('ANTHROPIC_BASE_URL', None)
            env.pop('ANTHROPIC_AUTH_TOKEN', None)

        return env

    def execute_task(self, prompt: str) -> bool:
        """Execute a task using Claude CLI (Bonsai or Direct)."""
        try:
            # Build command based on processing mode
            if self.config.processing_mode == "bonsai":
                cmd = [
                    "bonsai", "start", "claude",
                    "--permission-mode", "acceptEdits", "--dangerously-skip-permissions",
                    prompt
                ]
                self.logger.info(f"🤖 Executing Claude via Bonsai: {prompt[:100]}...")
            else:  # paid mode
                cmd = [
                    "claude",
                    "--model", "haiku",
                    "--permission-mode", "acceptEdits",
                    "--dangerously-skip-permissions",
                    prompt
                ]
                self.logger.info(f"🤖 Executing Claude Haiku (Paid): {prompt[:100]}...")

            env = self._prepare_environment()

            result = subprocess.run(
                cmd,
                env=env,
                capture_output=True,
                text=True,
                timeout=self.config.claude_timeout
            )

            if result.returncode == 0:
                self.logger.info("✅ Claude task completed successfully")
                return True
            else:
                self.logger.error(f"❌ Claude failed: {result.returncode}")
                return False

        except subprocess.TimeoutExpired:
            self.logger.error(f"⏱️ Timeout after {self.config.claude_timeout}s")
            return False
        except FileNotFoundError:
            cmd_name = "bonsai" if self.config.processing_mode == "bonsai" else "claude"
            self.logger.error(f"❌ '{cmd_name}' command not found. Make sure it's in your PATH.")
            return False
        except Exception as e:
            self.logger.error(f"❌ Error: {e}", exc_info=True)
            return False

    def execute_with_output(self, prompt: str) -> Tuple[bool, str]:
        """Execute a task and return success status and output."""
        try:
            # Build command based on processing mode
            if self.config.processing_mode == "bonsai":
                cmd = [
                    "bonsai", "start", "claude",
                    "--permission-mode", "acceptEdits", "--dangerously-skip-permissions",
                    prompt
                ]
                self.logger.info(f"🤖 Executing Claude via Bonsai (Output Mode): {prompt[:100]}...")
            else:  # paid mode
                cmd = [
                    "claude",
                    "--model", "haiku",
                    "--permission-mode", "acceptEdits",
                    "--dangerously-skip-permissions",
                    prompt
                ]
                self.logger.info(f"🤖 Executing Claude Haiku (Paid, Output Mode): {prompt[:100]}...")

            env = self._prepare_environment()

            result = subprocess.run(
                cmd,
                env=env,
                capture_output=True,
                text=True,
                timeout=self.config.claude_timeout
            )

            output = result.stdout
            if result.stderr:
                output += f"\nSTDERR: {result.stderr}"

            if result.returncode == 0:
                self.logger.info("✅ Claude task completed successfully")
                return True, output
            else:
                self.logger.error(f"❌ Claude failed: {result.returncode}")
                return False, output

        except Exception as e:
            self.logger.error(f"❌ Error: {e}", exc_info=True)
            return False, str(e)


class Orchestrator:
    """Main orchestrator with Silver Tier features."""

    def __init__(self, config: OrchestratorConfig):
        self.config = config
        self.folders = FolderManager(config.vault_path)
        self.shutdown_requested = False

        # Setup logging
        self.logger = self._setup_logging()
        
        # Setup Audit Logger
        try:
            self.audit_logger = JsonLogger("Orchestrator", config.vault_path)
        except Exception as e:
            self.logger.warning(f"Failed to initialize audit logger: {e}")
            self.audit_logger = None

        # Setup components
        self.claude = ClaudeExecutor(config, self.logger)
        self.analyzer = ActionAnalyzer()  # DEPRECATED: Keep for backward compatibility
        self.plan_generator = PlanGenerator()  # DEPRECATED: Keep for backward compatibility
        self.golden_flow = GoldenFlowPlanGenerator(config.vault_path)  # NEW: Golden Flow
        self.gmail_sender = GmailSender(self.logger)  # NEW: Email sender via Google Workspace MCP
        self.approval_handler = ApprovalHandler(self.folders, self.logger)
        self.skill_invoker = SkillInvoker(config, self.logger)

        # Setup Ralph Loop
        def agent_runner(prompt: str, history: List[str]) -> str:
            success, output = self.claude.execute_with_output(prompt)
            if not success:
                raise Exception(f"Claude execution failed: {output}")
            return output

        self.ralph_manager = RalphLoopManager(agent_runner=agent_runner, logger=self.logger)

        # Setup LinkedIn poster (for API mode)
        self.linkedin_poster = None
        if LINKEDIN_AVAILABLE:
            try:
                linkedin_config = LinkedInConfig.from_env()
                self.linkedin_poster = LinkedInPoster(linkedin_config)
                if linkedin_config.posting_mode == 'api':
                    self.logger.info("🔗 LinkedIn API posting enabled")
            except Exception as e:
                self.logger.warning(f"⚠️ Could not initialize LinkedIn poster: {e}")

        # Setup LLM Provider (Claude or CCR code)
        self.llm_provider = self._setup_llm_provider()

        # Setup Google Auth
        self._setup_google_auth()

        # Setup signal handlers
        self._setup_signal_handlers()

    def _setup_google_auth(self):
        """Load Google OAuth credentials from credentials.json if available."""
        creds_path = Path("credentials.json")
        if not creds_path.exists():
            self.logger.warning("⚠️ credentials.json not found. Google Workspace MCP may fail.")
            return

        try:
            with open(creds_path, 'r') as f:
                creds = json.load(f)
            
            # Handle both "installed" (desktop) and "web" types
            client_config = creds.get('installed') or creds.get('web')
            
            if client_config:
                os.environ['GOOGLE_OAUTH_CLIENT_ID'] = client_config.get('client_id', '')
                os.environ['GOOGLE_OAUTH_CLIENT_SECRET'] = client_config.get('client_secret', '')
                self.logger.info("🔑 Loaded Google OAuth credentials from file")
            else:
                self.logger.error("❌ Invalid credentials.json format: missing 'installed' or 'web' key")
                
        except Exception as e:
            self.logger.error(f"❌ Failed to load credentials.json: {e}")

    def _setup_llm_provider(self) -> Dict:
        """
        Setup LLM provider - Claude or CCR code.

        Checks .env for USE_CCR_CODE preference.
        Returns dict with 'command' and 'fallback_enabled'.
        """
        from ai_employee.utils.ccr_checker import check_ccr_available

        # Check .env preference
        use_ccr = os.getenv('USE_CCR_CODE', 'false').lower() == 'true'

        if use_ccr:
            # Verify CCR is available
            ccr_status = check_ccr_available()
            if ccr_status['available']:
                self.logger.info("🔀 Using CCR code (user preference via .env)")
                return {
                    'command': 'ccr code',  # IMPORTANT: 'ccr code' not just 'ccr'
                    'fallback_enabled': True
                }
            else:
                self.logger.warning("⚠️ CCR code requested but not available, falling back to Claude")

        # Default to Claude Haiku
        self.logger.info("🤖 Using Claude Haiku")
        return {
            'command': 'claude --model haiku',
            'fallback_enabled': False
        }

    def switch_to_ccr(self) -> bool:
        """
        Switch to CCR code (for dashboard use).

        Returns:
            bool: True if switch successful, False if CCR not available
        """
        from ai_employee.utils.ccr_checker import check_ccr_available

        ccr_status = check_ccr_available()
        if ccr_status['available']:
            self.llm_provider = {
                'command': 'ccr code',  # CRITICAL: 'ccr code' not just 'ccr'
                'fallback_enabled': True
            }
            self.logger.info("🔀 Switched to CCR code")
            return True
        else:
            self.logger.error("❌ CCR code not available")
            return False

    def switch_to_claude(self) -> bool:
        """
        Switch back to Claude Haiku.

        Returns:
            bool: Always True
        """
        self.llm_provider = {
            'command': 'claude --model haiku',
            'fallback_enabled': False
        }
        self.logger.info("🤖 Switched to Claude Haiku")
        return True

    def _setup_logging(self) -> logging.Logger:
        """Configure logging with file and console handlers."""
        logger = logging.getLogger('Orchestrator')
        logger.setLevel(getattr(logging, self.config.log_level))

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        logger.addHandler(console_handler)

        # File handler
        try:
            self.folders.ensure_all_exist()
            log_file = self.folders.logs / f'orchestrator_{datetime.now().strftime("%Y-%m-%d")}.log'
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.DEBUG)
            file_format = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            file_handler.setFormatter(file_format)
            logger.addHandler(file_handler)
        except Exception as e:
            logger.warning(f"Could not setup file logging: {e}")

        return logger

    def _setup_signal_handlers(self):
        """Setup handlers for graceful shutdown."""
        def signal_handler(signum, frame):
            self.logger.info(f"\n🛑 Received signal {signum}. Shutting down gracefully...")
            self.shutdown_requested = True

        signal.signal(signal.SIGTERM, signal_handler)
        signal.signal(signal.SIGINT, signal_handler)

    def process_inbox(self):
        """Move files from Inbox to Needs_Action."""
        inbox_files = self.folders.get_markdown_files(self.folders.inbox)
        if not inbox_files:
            return
        self.logger.info(f"📥 Found {len(inbox_files)} file(s) in Inbox")
        for file in inbox_files:
            try:
                self.folders.safe_move(file, self.folders.needs_action)
                self.logger.info(f"   → Moved: {file.name}")
            except Exception as e:
                self.logger.error(f"   ✗ Failed to move {file.name}: {e}")

    def process_needs_action(self):
        """Process files with HITL workflow and Plan generation."""
        pending_files = self.folders.get_markdown_files(self.folders.needs_action)
        if not pending_files:
            return
        self.logger.info(f"📋 Processing {len(pending_files)} file(s) in Needs_Action")
        for file_path in pending_files:
            try:
                self._process_single_file(file_path)
            except Exception as e:
                self.logger.error(f"❌ Error processing {file_path.name}: {e}", exc_info=True)

    def _process_single_file(self, file_path: Path):
        """Process a single file with full Silver Tier workflow and loop prevention."""
        content = self.folders.read_file(file_path)
        if not content:
            self.logger.warning(f"⚠️ Empty file: {file_path.name}")
            self.folders.safe_move(file_path, self.folders.errors)
            return

        self.logger.info(f"📄 Processing: {file_path.name}")

        # Use Golden Flow for risk assessment and plan generation
        try:
            plan_result = self.golden_flow.create_plan(file_path)
            requires_approval = plan_result['requires_approval']
            risk_assessment = plan_result['risk_assessment']

            # Log risk assessment
            risk_summary = " | ".join([f"{dim}: {level.upper()}" for dim, level in risk_assessment.items()])
            self.logger.info(f"📊 Risk Assessment: {risk_summary}")
            self.logger.info(f"📝 Plan created: {plan_result['plan_path'].name}")

            # Create approval reason from risk assessment
            high_risks = [dim for dim, level in risk_assessment.items() if level == 'high']
            medium_risks = [dim for dim, level in risk_assessment.items() if level == 'medium']
            if high_risks:
                reason = f"High risk: {', '.join(high_risks)}"
            elif medium_risks:
                reason = f"Medium risk: {', '.join(medium_risks)}"
            else:
                reason = "All risks low - auto-execute"

            if self.audit_logger:
                self.audit_logger.log_action("plan_created", {
                    "plan_file": plan_result['plan_path'].name,
                    "source_file": file_path.name,
                    "requires_approval": requires_approval,
                    "risk_assessment": risk_assessment
                })
        except Exception as e:
            self.logger.error(f"❌ Golden Flow plan generation failed: {e}")
            # Fallback to old analyzer
            requires_approval, reason = self.analyzer.requires_approval(file_path, content)
            if self.config.enable_plans:
                plan_content = self.plan_generator.create_plan(file_path, content, requires_approval, reason)
                plan_filename = f"PLAN_{file_path.stem}.md"
                plan_path = self.folders.plans / plan_filename
                plan_path.write_text(plan_content, encoding='utf-8')
                self.logger.info(f"📝 Created plan (fallback): {plan_filename}")

        if requires_approval and self.config.enable_hitl:
            self.logger.warning(f"⚠️ Approval required: {reason}")
            approval_path = self.approval_handler.create_approval_request(file_path, content, reason)

            # ** THE FIX: Move source file with SOURCE_ prefix to prevent re-processing **
            source_dest_path = self.folders.pending_approval / f"SOURCE_{file_path.name}"
            file_path.rename(source_dest_path)  # Direct rename since we have full target path

            self.logger.info(f"⏸️ Waiting for approval in /Pending_Approval. Source moved as: SOURCE_{file_path.name}")
            if self.audit_logger:
                self.audit_logger.log_action("approval_requested", {"reason": reason, "source_file": file_path.name, "approval_file": approval_path.name}, result="pending")
            return

        # Check if it's an email task - handle with Gmail sender
        email_details = self.gmail_sender.extract_email_details(content)
        if email_details:
            self.logger.info(f"📧 Detected email task to {email_details['to']}")
            success, message = self.gmail_sender.process_email_task(file_path, content)
            if success:
                self.logger.info(f"✅ Email sent successfully: {message}")
                if file_path.exists():
                    self.folders.safe_move(file_path, self.folders.done)
                if self.audit_logger:
                    self.audit_logger.log_action("email_sent", {
                        "file": file_path.name,
                        "to": email_details['to'],
                        "subject": email_details['subject']
                    }, result="success")
            else:
                self.logger.error(f"❌ Email sending failed: {message}")
                if file_path.exists():
                    self.folders.safe_move(file_path, self.folders.errors)
                if self.audit_logger:
                    self.audit_logger.log_action("email_sent", {
                        "file": file_path.name,
                        "to": email_details['to']
                    }, result="failed")
            return

        # Regular task execution (non-email)
        success = self._execute_with_skills(file_path, content) if self.config.enable_skills else self._execute_direct(file_path, content)

        if success:
            if file_path.exists():
                self.folders.safe_move(file_path, self.folders.done)
            else:
                self.logger.warning(f"File {file_path.name} not found (agent might have moved it).")
            self.logger.info(f"✅ Processed successfully: {file_path.name}")
        else:
            if file_path.exists():
                self.folders.safe_move(file_path, self.folders.errors)
            self.logger.error(f"❌ Failed to process. Moved to errors/: {file_path.name}")

    def _execute_with_skills(self, file_path: Path, content: str) -> bool:
        """Execute using Agent Skills."""
        skill_name = self._select_skill(content)
        if skill_name:
            prompt = f"Process the file: {file_path.name}"
            return self.skill_invoker.invoke_skill(skill_name, prompt)
        return self._execute_direct(file_path, content)

    def _select_skill(self, content: str) -> Optional[str]:
        """Select appropriate skill based on content."""
        content_lower = content.lower()
        available_skills = self.skill_invoker.get_available_skills()
        if 'linkedin' in content_lower and 'linkedin-poster' in available_skills: return 'linkedin-poster'
        if 'ceo' in content_lower or 'briefing' in content_lower and 'ceo-briefing' in available_skills: return 'ceo-briefing'
        if 'email' in content_lower and 'reply' in content_lower and 'email-responder' in available_skills: return 'email-responder'
        if 'task-executor' in available_skills: return 'task-executor'
        return None

    def _execute_direct(self, file_path: Path, content: str) -> bool:
        """Execute directly with Claude CLI."""
        prompt = (
            f"Process the file: {file_path.name} in Needs_Action folder. "
            f"Read it, execute required actions, and move to Done when complete. "
            f"Update the dashboard with a summary."
        )
        return self.claude.execute_task(prompt)

    def process_approved(self):
        """Execute approved actions and move to Done or Errors."""
        approved_files = self.folders.get_markdown_files(self.folders.approved)
        if not approved_files:
            return
        self.logger.info(f"✅ Processing {len(approved_files)} approved file(s)")

        for file in approved_files:
            try:
                content = self.folders.read_file(file)
                source_file_name = self._extract_source_file(content)

                if 'LINKEDIN_POST' in file.name or 'type: linkedin_post' in content:
                    self._handle_linkedin_post(file)
                    continue

                if source_file_name:
                    self.logger.info(f"🚀 Executing approved action for: {source_file_name}")
                    
                    # Find the original source file
                    source_file_path = self.folders.pending_approval / f"SOURCE_{source_file_name}"
                    if not source_file_path.exists():
                        self.logger.error(f"Source file {source_file_name} not found in Pending_Approval!")
                        if file.exists():
                            self.folders.safe_move(file, self.folders.errors)
                        continue

                    prompt = f"Execute the approved action from the original file: {source_file_path.name}"
                    success = self.skill_invoker.invoke_skill('task-executor', prompt)

                    if self.audit_logger:
                        self.audit_logger.log_action("approved_execution", {"source_file": source_file_name, "approval_file": file.name}, result="success" if success else "failed")

                    if success:
                        if source_file_path.exists():
                            self.folders.safe_move(source_file_path, self.folders.done)
                        else:
                            self.logger.warning(f"Source file {source_file_name} not found (agent might have moved it).")

                        # Check if approval file still exists before moving (skill might have moved it)
                        if file.exists():
                            self.folders.safe_move(file, self.folders.done)
                        else:
                            self.logger.info(f"✅ Approval file already moved by skill: {file.name}")

                        self.logger.info(f"✅ Approved action for {source_file_name} completed.")
                    else:
                        if source_file_path.exists():
                            self.folders.safe_move(source_file_path, self.folders.errors)

                        # Check if approval file still exists before moving
                        if file.exists():
                            self.folders.safe_move(file, self.folders.errors)

                        self.logger.error(f"❌ Approved action for {source_file_name} failed. Moved to errors.")
                else:
                    self.logger.warning(f"No source_file found in {file.name}. Archiving.")
                    if file.exists():
                        self.folders.safe_move(file, self.folders.done)
                    else:
                        self.logger.info(f"File {file.name} already moved by skill")

            except Exception as e:
                self.logger.error(f"   ✗ Failed to process {file.name}: {e}")
                # Check if file still exists before moving to errors (skill might have moved it)
                if file.exists():
                    self.folders.safe_move(file, self.folders.errors)
                else:
                    self.logger.info(f"File {file.name} already moved by skill (exception case)")
    
    def _handle_linkedin_post(self, file: Path):
        """Handle approved LinkedIn post."""
        self.logger.info(f"📱 LinkedIn post approved: {file.name}")
        posted_successfully = False
        if self.linkedin_poster and self.linkedin_poster.config.posting_mode == 'api':
            try:
                posted_successfully = self.linkedin_poster.post_approved_content(file)
            except Exception as e:
                self.logger.error(f"   ❌ API posting failed: {e}")
        
        if not posted_successfully:
            self.logger.info("   📋 Manual posting may be required.")
        
        if self.audit_logger:
            self.audit_logger.log_action("linkedin_post", {"file": file.name, "mode": "api" if posted_successfully else "manual"}, result="success" if posted_successfully else "manual_required")
        
        self.folders.safe_move(file, self.folders.done)


    def _extract_source_file(self, content: str) -> Optional[str]:
        """Extract source file name from approval request."""
        match = re.search(r'source_file:\s*(.+)', content)
        if match:
            return match.group(1).strip()
        return None

    def process_rejected(self):
        """Move rejected approvals and their source files to Done."""
        rejected_files = self.folders.get_markdown_files(self.folders.rejected)
        if not rejected_files:
            return
        self.logger.info(f"❌ Processing {len(rejected_files)} rejected file(s)")

        for file in rejected_files:
            try:
                content = self.folders.read_file(file)
                source_file_name = self._extract_source_file(content)
                if source_file_name:
                    source_file_path = self.folders.pending_approval / f"SOURCE_{source_file_name}"
                    if source_file_path.exists():
                        self.folders.safe_move(source_file_path, self.folders.rejected)
                
                self.folders.safe_move(file, self.folders.rejected)
                self.logger.info(f"   → REJECTED: {file.name}")
                if self.audit_logger:
                    self.audit_logger.log_action("approval_rejected", {"file": file.name}, result="success")
            except Exception as e:
                self.logger.error(f"   ✗ Failed to process rejected file: {e}")

    def run_cycle(self):
        """Run one complete orchestration cycle with Silver Tier features."""
        self.logger.debug("🔄 Starting orchestration cycle")
        try:
            self.process_approved()
            self.process_rejected()
            self.process_inbox()
            self.process_needs_action()
            if self.config.enable_plans:
                self._monitor_plans()
        except Exception as e:
            self.logger.error(f"❌ Error in orchestration cycle: {e}", exc_info=True)

    def _monitor_plans(self):
        """Monitor Plans folder for active plans and run Ralph Loop."""
        plan_files = self.folders.get_markdown_files(self.folders.plans)
        if not plan_files:
            return
            
        for plan_file in plan_files:
            try:
                content = self.folders.read_file(plan_file)
                
                # Check status - only process 'ready' plans
                if "status: ready" not in content and "status: active" not in content:
                    continue
                    
                # Mark as in-progress to avoid re-triggering immediately?
                # For now, RalphLoopManager is blocking in the current implementation (synchronous loop)
                # so we don't need to worry about concurrency within a single orchestrator cycle.
                
                # Extract source file to watch
                source_match = re.search(r'source_file:\s*(.+)', content)
                source_file_path = None
                if source_match:
                    source_name = source_match.group(1).strip()
                    # It could be in Needs_Action or Pending_Approval (if coming back from approval)
                    # We assume Needs_Action for now as per PlanGenerator
                    source_file_path = self.folders.needs_action / source_name
                    if not source_file_path.exists():
                        # Check Pending_Approval just in case
                        source_file_path = self.folders.pending_approval / f"SOURCE_{source_name}"
                        if not source_file_path.exists():
                            self.logger.warning(f"⚠️ Source file {source_name} for plan {plan_file.name} not found.")
                            # Don't skip, maybe the plan has enough info? 
                            # But RalphLoop needs file_to_watch for success criteria in our current strategy
                            # If file missing, maybe it's already done?
                            continue

                self.logger.info(f"🔄 Starting Ralph Loop for Plan: {plan_file.name}")
                
                # Update plan status to 'in_progress'
                new_content = content.replace("status: ready", "status: in_progress")
                plan_file.write_text(new_content, encoding='utf-8')
                
                # Run Loop
                task_prompt = f"Execute the plan in {plan_file.name}. \n\nContent:\n{content}"
                # We use a dummy verification command because we rely on file_to_watch for now
                # In Gold tier, we'd extract a specific verification step.
                verification_cmd = "true" 
                
                result = self.ralph_manager.start_loop(
                    task_prompt=task_prompt,
                    verification_command=verification_cmd,
                    max_iterations=10,
                    file_to_watch=str(source_file_path) if source_file_path else None
                )
                
                if result.success:
                    self.logger.info(f"✅ Ralph Loop completed for {plan_file.name}")
                    # Update Plan to done
                    final_content = new_content.replace("status: in_progress", "status: completed")
                    final_content += "\n\n## Execution Log\n" + "\n".join(result.history)
                    plan_file.write_text(final_content, encoding='utf-8')
                    # Move plan to Done? Or keep in Plans? Spec says Plans folder.
                    # Let's move to Done to keep Plans folder clean? 
                    # Actually spec says /Plans/PLAN_*.md. Let's keep it there but marked completed.
                else:
                    self.logger.error(f"❌ Ralph Loop failed for {plan_file.name}")
                    # Update Plan to failed
                    failed_content = new_content.replace("status: in_progress", "status: failed")
                    failed_content += "\n\n## Execution Log\n" + "\n".join(result.history)
                    plan_file.write_text(failed_content, encoding='utf-8')

            except Exception as e:
                self.logger.error(f"Error processing plan {plan_file.name}: {e}")

    def run(self):
        """Main run loop."""
        import typer
        self.folders.ensure_all_exist()
        typer.secho("=" * 70, fg=typer.colors.CYAN)
        typer.secho("🚀 AI Employee Orchestrator - Gold Tier Edition", fg=typer.colors.GREEN, bold=True)
        typer.secho("=" * 70, fg=typer.colors.CYAN)
        self.logger.info(f"Vault: {self.config.vault_path}")
        self.logger.info(f"Mode: {self.config.processing_mode.upper()}")
        typer.secho("=" * 70, fg=typer.colors.CYAN)

        self.logger.info("Orchestrator started with Gold Tier features")
        try:
            while not self.shutdown_requested:
                self.run_cycle()
                time.sleep(self.config.check_interval)
        except KeyboardInterrupt:
            self.logger.info("Keyboard interrupt received")
        finally:
            self.logger.info("Orchestrator stopped")
            typer.echo("\n👋 Goodbye!")


def main():
    """Entry point."""
    import logging
    try:
        config = OrchestratorConfig.from_env()
        orchestrator = Orchestrator(config)
        orchestrator.run()
    except Exception as e:
        logging.getLogger("ai-employee").error(f"❌ Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()