#!/usr/bin/env python3
"""
AI Employee Orchestrator - Enhanced with Silver Tier Features
- HITL Approval Workflow
- Plan.md Generation
- Agent Skills Integration
- MCP Server Support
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
    processing_mode: str = "paid"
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
            processing_mode=os.getenv('PROCESSING_MODE', 'paid').lower(),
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

    def ensure_all_exist(self):
        """Create all necessary folders."""
        for folder in [self.inbox, self.needs_action, self.plans, self.approved,
                      self.pending_approval, self.rejected, self.done, self.logs]:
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
            if '@' in content and 'send' in content_lower:
                return True, "email_action"

        # Check for social media posts
        if any(kw in content_lower or kw in filename_lower for kw in ActionAnalyzer.SOCIAL_KEYWORDS):
            return True, "social_media_post"

        # Check for deletion actions
        if any(kw in content_lower for kw in ActionAnalyzer.DELETE_KEYWORDS):
            return True, "delete_action"

        return False, "no_approval_needed"


class PlanGenerator:
    """Generates Plan.md files following document template."""

    @staticmethod
    def create_plan(file_path: Path, content: str, requires_approval: bool, reason: str) -> str:
        """
        Create a plan file content.

        Args:
            file_path: Original file path
            content: File content
            requires_approval: Whether approval is needed
            reason: Reason for approval

        Returns:
            str: Plan file content
        """
        timestamp = datetime.now().isoformat()
        objective = PlanGenerator._extract_objective(content)
        steps = PlanGenerator._generate_steps(content, requires_approval)

        plan_content = f"""---
source_file: {file_path.name}
created: {timestamp}
status: {"pending_approval" if requires_approval else "ready"}
requires_approval: {str(requires_approval).lower()}
approval_reason: {reason}
---

# Plan: {file_path.stem}

## Objective
{objective}

## Steps
{steps}

## Approval Required
{"⚠️ This action requires human approval. See /Pending_Approval/" if requires_approval else "✅ No approval required. Ready for execution."}

## Original Content
```
{content[:500]}...
```

---
*Generated by AI Employee Orchestrator*
*Following Silver Tier HITL Pattern*
"""
        return plan_content

    @staticmethod
    def _extract_objective(content: str) -> str:
        """Extract objective from content."""
        lines = content.strip().split('\n')
        # Try to find a header or first meaningful line
        for line in lines[:10]:
            line = line.strip('#').strip()
            if line and len(line) > 10:
                return line[:200]
        return "Process the task described in the source file"

    @staticmethod
    def _generate_steps(content: str, requires_approval: bool) -> str:
        """Generate steps based on content."""
        steps = []
        steps.append("- [x] Analyze file content")
        steps.append("- [x] Create execution plan")

        # Add content-specific steps
        if 'email' in content.lower():
            steps.append("- [ ] Draft email response")
            steps.append("- [ ] Send email" + (" (REQUIRES APPROVAL)" if requires_approval else ""))
        elif 'payment' in content.lower() or 'invoice' in content.lower():
            steps.append("- [ ] Generate invoice/payment document")
            steps.append("- [ ] Process payment (REQUIRES APPROVAL)")
        elif 'linkedin' in content.lower() or 'post' in content.lower():
            steps.append("- [ ] Draft social media post")
            steps.append("- [ ] Publish post (REQUIRES APPROVAL)")
        else:
            steps.append("- [ ] Execute required actions")

        steps.append("- [ ] Log completion")
        steps.append("- [ ] Move to Done")

        return '\n'.join(steps)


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

        approval_content = f"""---
type: approval_request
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

## To Approve This Action

**Move this file to `/Approved` folder**

```bash
mv "{approval_filename}" ../Approved/
```

## To Reject This Action

**Move this file to `/Rejected` folder**

```bash
mv "{approval_filename}" ../Rejected/
```

## Notes
- This request will expire at end of day
- You can add comments above before approving/rejecting
- Original file: `Needs_Action/{file_path.name}`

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
        Invoke a Claude Code skill.

        Args:
            skill_name: Name of the skill
            prompt: Prompt to pass to the skill

        Returns:
            bool: True if successful
        """
        try:
            self.logger.info(f"🎯 Invoking skill: /{skill_name}")

            cmd = [
                "claude",
                "--permission-mode", "acceptEdits",
                f"/{skill_name}",
                prompt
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
                self.logger.error(f"❌ Skill /{skill_name} failed: {result.returncode}")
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
        """Execute a task using Claude CLI with auto-approval."""
        try:
            cmd = [
                "claude",
                "--permission-mode", "acceptEdits",
                prompt
            ]

            self.logger.info(f"🤖 Executing Claude: {prompt[:100]}...")

            env = self._prepare_environment()

            result = subprocess.run(
                cmd,
                env=env,
                capture_output=True,
                text=True,
                timeout=self.config.claude_timeout
            )

            if result.stdout:
                self.logger.debug(f"Claude output:\n{result.stdout}")

            if result.stderr:
                self.logger.warning(f"Claude stderr:\n{result.stderr}")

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
            self.logger.error("❌ Claude CLI not found")
            return False

        except Exception as e:
            self.logger.error(f"❌ Error: {e}", exc_info=True)
            return False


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
        self.analyzer = ActionAnalyzer()
        self.plan_generator = PlanGenerator()
        self.approval_handler = ApprovalHandler(self.folders, self.logger)
        self.skill_invoker = SkillInvoker(config, self.logger)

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

        # Setup signal handlers
        self._setup_signal_handlers()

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
                new_path = self.folders.safe_move(file, self.folders.needs_action)
                self.logger.info(f"   → Moved: {file.name}")
            except Exception as e:
                self.logger.error(f"   ✗ Failed to move {file.name}: {e}")

    def process_needs_action(self):
        """
        Process files with HITL workflow and Plan generation.
        Silver Tier Enhancement: Creates Plan.md and approval requests.
        """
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
        """Process a single file with full Silver Tier workflow."""

        # Step 1: Read content
        content = self.folders.read_file(file_path)
        if not content:
            self.logger.warning(f"⚠️ Empty file: {file_path.name}")
            return

        self.logger.info(f"📄 Processing: {file_path.name}")

        # Step 2: Analyze if approval needed
        requires_approval, reason = self.analyzer.requires_approval(file_path, content)

        # Step 3: Generate Plan.md (if enabled)
        if self.config.enable_plans:
            plan_content = self.plan_generator.create_plan(
                file_path, content, requires_approval, reason
            )

            plan_filename = f"PLAN_{file_path.stem}.md"
            plan_path = self.folders.plans / plan_filename
            plan_path.write_text(plan_content, encoding='utf-8')
            self.logger.info(f"📝 Created plan: {plan_filename}")
            
            if self.audit_logger:
                self.audit_logger.log_action(
                    action_type="plan_created",
                    parameters={
                        "plan_file": plan_filename,
                        "source_file": file_path.name,
                        "requires_approval": requires_approval
                    }
                )

        # Step 4: HITL Approval workflow (if needed and enabled)
        if requires_approval and self.config.enable_hitl:
            self.logger.warning(f"⚠️ Approval required: {reason}")
            approval_path = self.approval_handler.create_approval_request(file_path, content, reason)
            self.logger.info(f"⏸️ Waiting for approval in /Pending_Approval")
            
            if self.audit_logger:
                self.audit_logger.log_action(
                    action_type="approval_requested",
                    parameters={
                        "reason": reason,
                        "source_file": file_path.name,
                        "approval_file": approval_path.name
                    },
                    result="pending"
                )
            return  # Stop here, wait for human approval

        # Step 5: Execute action using skills (if enabled) or direct Claude
        if self.config.enable_skills:
            self._execute_with_skills(file_path, content)
        else:
            self._execute_direct(file_path, content)

    def _execute_with_skills(self, file_path: Path, content: str):
        """Execute using Agent Skills."""

        # Determine which skill to use
        skill_name = self._select_skill(content)

        if skill_name:
            prompt = f"Process the file: {file_path.name}"
            success = self.skill_invoker.invoke_skill(skill_name, prompt)
        else:
            # Fallback to direct execution
            self._execute_direct(file_path, content)

    def _select_skill(self, content: str) -> Optional[str]:
        """Select appropriate skill based on content."""
        content_lower = content.lower()

        available_skills = self.skill_invoker.get_available_skills()

        if 'linkedin' in content_lower and 'linkedin-poster' in available_skills:
            return 'linkedin-poster'
        elif 'ceo' in content_lower or 'briefing' in content_lower and 'ceo-briefing' in available_skills:
            return 'ceo-briefing'
        elif 'process-tasks' in available_skills:
            return 'process-tasks'  # Default processing skill

        return None

    def _execute_direct(self, file_path: Path, content: str):
        """Execute directly with Claude CLI."""
        prompt = (
            f"Process the file: {file_path.name} in Needs_Action folder. "
            f"Read it, execute required actions, and move to Done when complete. "
            f"Update the dashboard with a summary."
        )

        success = self.claude.execute_task(prompt)

        if success:
            self.logger.info(f"✅ Completed: {file_path.name}")
        else:
            self.logger.warning(f"⚠️ Issues with: {file_path.name}")

    def process_approved(self):
        """
        Execute approved actions and move to Done.
        Silver Tier Enhancement: Executes actions that were approved.
        """
        approved_files = self.folders.get_markdown_files(self.folders.approved)

        if not approved_files:
            return

        self.logger.info(f"✅ Processing {len(approved_files)} approved file(s)")

        for file in approved_files:
            try:
                content = self.folders.read_file(file)

                # Check if it's a LinkedIn post (special handling)
                if 'LINKEDIN_POST' in file.name or 'type: linkedin_post' in content:
                    self.logger.info(f"📱 LinkedIn post approved: {file.name}")

                    # Try API posting if available
                    posted_successfully = False
                    if self.linkedin_poster and self.linkedin_poster.config.posting_mode == 'api':
                        try:
                            posted_successfully = self.linkedin_poster.post_approved_content(file)
                        except Exception as e:
                            self.logger.error(f"   ❌ API posting failed: {e}")
                            posted_successfully = False

                    if not posted_successfully and self.linkedin_poster and self.linkedin_poster.config.posting_mode == 'api':
                        self.logger.info("   📋 Please post manually on LinkedIn.com instead")
                    elif not self.linkedin_poster or self.linkedin_poster.config.posting_mode == 'manual':
                        self.logger.info("   📋 Please post manually on LinkedIn.com")
                    
                    if self.audit_logger:
                        self.audit_logger.log_action(
                            action_type="linkedin_post",
                            parameters={"file": file.name, "mode": "api" if posted_successfully else "manual"},
                            approval_status="approved",
                            result="success" if posted_successfully else "manual_required"
                        )

                    # Move to Done with POSTED prefix
                    prefix = "POSTED"
                    timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
                    new_name = f"{prefix}-{timestamp}-{file.name}"
                    target_path = self.folders.done / new_name
                    file.rename(target_path)
                    self.logger.info(f"   → {prefix}: {file.name}")
                    continue

                # Extract original source file from approval metadata
                source_file = self._extract_source_file(content)

                if source_file:
                    self.logger.info(f"🚀 Executing approved action: {source_file}")

                    # Execute the approved action
                    success = False
                    if self.config.enable_skills:
                        prompt = f"Execute the approved action from: {source_file}"
                        success = self.skill_invoker.invoke_skill('process-tasks', prompt)
                    else:
                        prompt = f"Execute the approved action from Needs_Action/{source_file}"
                        success = self.claude.execute_task(prompt)
                    
                    if self.audit_logger:
                        self.audit_logger.log_action(
                            action_type="approved_execution",
                            parameters={"source_file": source_file, "approval_file": file.name},
                            approval_status="approved",
                            result="success" if success else "failed"
                        )

                # Move approval file to Done with prefix
                prefix = self._determine_prefix(file.name)
                timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
                new_name = f"{prefix}-{timestamp}-{file.name}"
                target_path = self.folders.done / new_name

                file.rename(target_path)
                self.logger.info(f"   → {prefix}: {file.name}")

            except Exception as e:
                self.logger.error(f"   ✗ Failed to process {file.name}: {e}")
                if self.audit_logger:
                    self.audit_logger.log_action(
                        action_type="execution_error",
                        parameters={"file": file.name, "error": str(e)},
                        result="error"
                    )

    def _extract_source_file(self, content: str) -> Optional[str]:
        """Extract source file name from approval request."""
        match = re.search(r'source_file:\s*(.+)', content)
        if match:
            return match.group(1).strip()
        return None

    def _determine_prefix(self, filename: str) -> str:
        """Determine prefix based on filename/content."""
        name_lower = filename.lower()
        if 'linkedin' in name_lower or 'social' in name_lower:
            return "POSTED"
        elif 'email' in name_lower:
            return "SENT"
        elif 'payment' in name_lower:
            return "PAID"
        else:
            return "APPROVED"

    def process_rejected(self):
        """Move rejected approvals to Done with REJECTED prefix."""
        rejected_files = self.folders.get_markdown_files(self.folders.rejected)

        if not rejected_files:
            return

        self.logger.info(f"❌ Processing {len(rejected_files)} rejected file(s)")

        for file in rejected_files:
            try:
                timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
                new_name = f"REJECTED-{timestamp}-{file.name}"
                target_path = self.folders.done / new_name

                file.rename(target_path)
                self.logger.info(f"   → REJECTED: {file.name}")
            except Exception as e:
                self.logger.error(f"   ✗ Failed: {e}")

    def run_cycle(self):
        """Run one complete orchestration cycle with Silver Tier features."""
        self.logger.debug("🔄 Starting orchestration cycle")

        try:
            # Process in order:
            # 1. Approved → Execute approved actions
            # 2. Rejected → Archive rejected requests
            # 3. Inbox → Move to Needs_Action
            # 4. Needs_Action → Analyze, Plan, Request Approval or Execute

            self.process_approved()
            self.process_rejected()
            self.process_inbox()
            self.process_needs_action()

        except Exception as e:
            self.logger.error(f"❌ Error in orchestration cycle: {e}", exc_info=True)

    def run(self):
        """Main run loop."""
        self.folders.ensure_all_exist()

        # Print startup banner
        print("=" * 70)
        print("🚀 AI Employee Orchestrator - Silver Tier Edition")
        print("=" * 70)
        print(f"📁 Vault: {self.config.vault_path}")
        print(f"🤖 Mode: {self.config.processing_mode.upper()}")
        print(f"⏱️  Check Interval: {self.config.check_interval}s")
        print(f"✅ HITL Approval: {'Enabled' if self.config.enable_hitl else 'Disabled'}")
        print(f"📝 Plan Generation: {'Enabled' if self.config.enable_plans else 'Disabled'}")
        print(f"🎯 Agent Skills: {'Enabled' if self.config.enable_skills else 'Disabled'}")

        if self.config.enable_skills:
            skills = self.skill_invoker.get_available_skills()
            print(f"   Available Skills: {', '.join(skills) if skills else 'None'}")

        print("=" * 70)

        self.logger.info("Orchestrator started with Silver Tier features")

        try:
            while not self.shutdown_requested:
                self.run_cycle()

                # Wait for next cycle
                for _ in range(self.config.check_interval):
                    if self.shutdown_requested:
                        break
                    time.sleep(1)

        except KeyboardInterrupt:
            self.logger.info("Keyboard interrupt received")

        except Exception as e:
            self.logger.error(f"Fatal error: {e}", exc_info=True)

        finally:
            self.logger.info("Orchestrator stopped")
            print("\n👋 Goodbye!")


def main():
    """Entry point."""
    try:
        config = OrchestratorConfig.from_env()
        orchestrator = Orchestrator(config)
        orchestrator.run()

    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
