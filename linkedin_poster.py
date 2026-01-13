#!/usr/bin/env python3
"""
LinkedIn Poster - Silver Tier Requirement #3
Automatically generates LinkedIn posts about business to generate sales.

Supports two modes:
1. Manual Mode: Generates post content for human to post (default, no API needed)
2. API Mode: Uses LinkedIn API to post automatically (requires credentials)
"""

import os
import sys
import logging
import json
import requests
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List
from dataclasses import dataclass
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


@dataclass
class LinkedInConfig:
    """Configuration for LinkedIn poster."""
    vault_path: Path
    posting_mode: str = "manual"  # "manual" or "api"
    post_frequency: str = "weekly"  # "daily", "weekly", "biweekly"
    auto_generate: bool = True
    require_approval: bool = True
    access_token: Optional[str] = None

    @classmethod
    def from_env(cls) -> 'LinkedInConfig':
        """Create config from environment variables."""
        vault_path = Path(os.getenv('VAULT_PATH', Path.cwd()))

        return cls(
            vault_path=vault_path,
            posting_mode=os.getenv('LINKEDIN_MODE', 'manual').lower(),
            post_frequency=os.getenv('LINKEDIN_FREQUENCY', 'weekly').lower(),
            auto_generate=os.getenv('LINKEDIN_AUTO_GENERATE', 'true').lower() == 'true',
            require_approval=os.getenv('LINKEDIN_REQUIRE_APPROVAL', 'true').lower() == 'true',
            access_token=os.getenv('LINKEDIN_ACCESS_TOKEN')
        )


class LinkedInAPIClient:
    """Simple LinkedIn API client for posting."""

    API_BASE = "https://api.linkedin.com/v2"

    def __init__(self, access_token: str, logger: logging.Logger):
        """Initialize LinkedIn API client.

        Args:
            access_token: LinkedIn OAuth2 access token
            logger: Logger instance
        """
        self.access_token = access_token
        self.logger = logger
        self.person_id = None

    def get_person_id(self) -> Optional[str]:
        """Get the authenticated user's LinkedIn person ID."""
        if self.person_id:
            return self.person_id

        try:
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            }

            response = requests.get(f'{self.API_BASE}/me', headers=headers)
            response.raise_for_status()

            data = response.json()
            self.person_id = data.get('id')

            if self.person_id:
                self.logger.info(f"✅ LinkedIn user authenticated: {self.person_id}")
                return self.person_id
            else:
                self.logger.error("❌ Could not retrieve person ID from LinkedIn")
                return None

        except requests.exceptions.RequestException as e:
            self.logger.error(f"❌ LinkedIn API error (get person ID): {e}")
            return None

    def post_to_linkedin(self, post_content: str) -> bool:
        """Post content to LinkedIn.

        Args:
            post_content: Text content to post

        Returns:
            True if successful, False otherwise
        """
        try:
            # Get person ID first
            person_id = self.get_person_id()
            if not person_id:
                return False

            # Prepare post data
            post_data = {
                "author": f"urn:li:person:{person_id}",
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.ShareContent": {
                        "shareCommentary": {
                            "text": post_content
                        },
                        "shareMediaCategory": "NONE"
                    }
                },
                "visibility": {
                    "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
                }
            }

            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json',
                'X-Restli-Protocol-Version': '2.0.0'
            }

            # Post to LinkedIn
            response = requests.post(
                f'{self.API_BASE}/ugcPosts',
                headers=headers,
                json=post_data
            )
            response.raise_for_status()

            post_id = response.json().get('id', 'unknown')
            self.logger.info(f"✅ Successfully posted to LinkedIn! Post ID: {post_id}")

            return True

        except requests.exceptions.HTTPError as e:
            self.logger.error(f"❌ LinkedIn API HTTP error: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_data = e.response.json()
                    self.logger.error(f"   Error details: {error_data}")
                except:
                    self.logger.error(f"   Response text: {e.response.text}")
            return False

        except requests.exceptions.RequestException as e:
            self.logger.error(f"❌ LinkedIn API request error: {e}")
            return False

        except Exception as e:
            self.logger.error(f"❌ Unexpected error posting to LinkedIn: {e}")
            return False


class LinkedInPostGenerator:
    """Generates LinkedIn post content based on business activities."""

    # Post templates for different categories
    TEMPLATES = {
        'project_completion': [
            "🎉 Just completed {project_name}! {description}\n\n💡 Key learnings: {learnings}\n\n#Success #ProjectManagement #BusinessGrowth",
            "Proud to announce the successful delivery of {project_name}.\n\n{description}\n\nAlways exciting to help clients achieve their goals! 🚀\n\n#ClientSuccess #Business",
        ],
        'milestone': [
            "🎯 Milestone achieved! {achievement}\n\n{description}\n\nGrateful for the journey and excited for what's next!\n\n#Growth #Business #Milestone",
            "Celebrating a major milestone: {achievement}!\n\n{description}\n\n#BusinessGrowth #Achievement #Success",
        ],
        'insight': [
            "💡 {insight_title}\n\n{description}\n\nWhat are your thoughts? Share in the comments! 👇\n\n#Business #Insights #Learning",
            "Quick insight: {insight_title}\n\n{description}\n\n#BusinessTips #Entrepreneurship",
        ],
        'automation_win': [
            "🤖 Automation Win! {automation_name}\n\n{description}\n\nResult: {result}\n\n#Automation #AI #Productivity #TechInnovation",
            "Just automated {automation_name}!\n\n{description}\n\n{result}\n\nWhat repetitive tasks are you automating?\n\n#AIEmployee #Automation",
        ],
        'service_offering': [
            "🔧 Offering: {service_name}\n\n{description}\n\nInterested? Let's connect! 💼\n\n#Services #Business #Consulting",
            "Looking to {service_value}?\n\n{description}\n\nDM me to discuss how I can help!\n\n#BusinessServices #Growth",
        ]
    }

    def __init__(self, vault_path: Path, logger: logging.Logger):
        self.vault_path = vault_path
        self.logger = logger
        self.business_goals_file = vault_path / "Business_Goals.md"
        self.done_folder = vault_path / "Done"

    def generate_from_completed_tasks(self) -> List[Dict]:
        """Generate post ideas from recently completed tasks."""
        posts = []

        # Check Done folder for recent completions
        if self.done_folder.exists():
            recent_files = sorted(
                self.done_folder.glob("*.md"),
                key=lambda p: p.stat().st_mtime,
                reverse=True
            )[:5]  # Last 5 completed

            for file in recent_files:
                try:
                    content = file.read_text(encoding='utf-8')
                    post = self._extract_post_from_task(file.name, content)
                    if post:
                        posts.append(post)
                except Exception as e:
                    self.logger.error(f"Error reading {file.name}: {e}")

        return posts

    def generate_business_update(self) -> Optional[Dict]:
        """Generate a business update post from Business_Goals."""
        if not self.business_goals_file.exists():
            return None

        try:
            content = self.business_goals_file.read_text(encoding='utf-8')

            # Extract active projects
            projects = self._extract_projects(content)
            if projects:
                return {
                    'type': 'business_update',
                    'template': 'milestone',
                    'variables': {
                        'achievement': f"Working on {len(projects)} exciting projects",
                        'description': f"Currently focused on: {', '.join(projects[:3])}. Always looking to deliver value and exceed expectations!"
                    },
                    'hashtags': ['Business', 'Growth', 'Projects']
                }
        except Exception as e:
            self.logger.error(f"Error generating business update: {e}")

        return None

    def generate_automation_post(self) -> Dict:
        """Generate a post about AI Employee automation."""
        return {
            'type': 'automation_win',
            'template': 'automation_win',
            'variables': {
                'automation_name': 'my Personal AI Employee system',
                'description': 'Built an autonomous system that monitors Gmail, WhatsApp, and handles tasks 24/7 using Claude Code and Obsidian.',
                'result': '⏰ Saves 10+ hours/week\n🎯 Never miss urgent messages\n🤖 Fully automated with HITL approval'
            },
            'hashtags': ['AI', 'Automation', 'ClaudeCode', 'Productivity']
        }

    def generate_service_post(self) -> Dict:
        """Generate a post about services offered."""
        return {
            'type': 'service_offering',
            'template': 'service_offering',
            'variables': {
                'service_name': 'AI Automation & Development Services',
                'description': 'Specializing in building AI-powered automation systems, custom agents, and business process optimization. Help businesses save time and scale operations.',
                'service_value': 'automate your business operations'
            },
            'hashtags': ['AIServices', 'BusinessAutomation', 'Consulting']
        }

    def _extract_post_from_task(self, filename: str, content: str) -> Optional[Dict]:
        """Extract post-worthy content from completed task."""
        # Check if it's a significant completion
        if 'APPROVED' in filename or 'POSTED' in filename:
            # Extract meaningful info
            lines = content.split('\n')
            title = lines[0].strip('#').strip() if lines else "Task completed"

            return {
                'type': 'project_completion',
                'template': 'project_completion',
                'variables': {
                    'project_name': title[:100],
                    'description': 'Successfully delivered another project with great results!',
                    'learnings': 'Continuous improvement and client satisfaction'
                },
                'hashtags': ['ProjectCompletion', 'ClientSuccess']
            }

        return None

    def _extract_projects(self, content: str) -> List[str]:
        """Extract active projects from Business_Goals."""
        projects = []
        in_projects_section = False

        for line in content.split('\n'):
            if '### Active Projects' in line:
                in_projects_section = True
                continue

            if in_projects_section:
                if line.startswith('###'):
                    break
                if line.strip().startswith('1.') or line.strip().startswith('-'):
                    # Extract project name
                    project = line.strip().lstrip('1234567890.-').split(':')[0].strip('*').strip()
                    if project:
                        projects.append(project)

        return projects

    def create_post_content(self, post_data: Dict) -> str:
        """Create final post content from template and variables."""
        template_type = post_data.get('template', 'milestone')
        variables = post_data.get('variables', {})
        hashtags = post_data.get('hashtags', [])

        # Get template
        templates = self.TEMPLATES.get(template_type, self.TEMPLATES['milestone'])
        template = templates[0]  # Use first template

        # Fill template
        try:
            post_content = template.format(**variables)
        except KeyError as e:
            self.logger.warning(f"Missing variable {e}, using generic template")
            post_content = f"{variables.get('description', 'Business update')}\n\n"
            post_content += " ".join(f"#{tag}" for tag in hashtags)

        return post_content


class LinkedInPoster:
    """Main LinkedIn poster with HITL approval workflow."""

    def __init__(self, config: LinkedInConfig):
        self.config = config
        self.vault_path = config.vault_path

        # Setup folders
        self.pending_approval = self.vault_path / "Pending_Approval"
        self.approved = self.vault_path / "Approved"
        self.done = self.vault_path / "Done"
        self.linkedin_drafts = self.vault_path / "LinkedIn_Drafts"

        # Ensure folders exist
        self.linkedin_drafts.mkdir(exist_ok=True)

        # Setup logging
        self.logger = self._setup_logging()

        # Setup post generator
        self.generator = LinkedInPostGenerator(self.vault_path, self.logger)

        # Setup API client if in API mode
        self.api_client = None
        if config.posting_mode == 'api' and config.access_token:
            self.api_client = LinkedInAPIClient(config.access_token, self.logger)
            self.logger.info("🔗 LinkedIn API mode enabled")
        elif config.posting_mode == 'api' and not config.access_token:
            self.logger.warning("⚠️ API mode set but no access token provided. Falling back to manual mode.")
            self.config.posting_mode = 'manual'

    def _setup_logging(self) -> logging.Logger:
        """Setup logging."""
        logger = logging.getLogger('LinkedInPoster')
        logger.setLevel(logging.INFO)

        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

        return logger

    def generate_weekly_post(self) -> bool:
        """Generate a LinkedIn post for the week."""
        self.logger.info("🔄 Generating weekly LinkedIn post...")

        # Generate post ideas
        post_ideas = []

        # 1. Automation win post (one-time or periodic)
        post_ideas.append(self.generator.generate_automation_post())

        # 2. Business update
        business_post = self.generator.generate_business_update()
        if business_post:
            post_ideas.append(business_post)

        # 3. Service offering
        post_ideas.append(self.generator.generate_service_post())

        # 4. Recent completions
        completion_posts = self.generator.generate_from_completed_tasks()
        post_ideas.extend(completion_posts)

        if not post_ideas:
            self.logger.warning("⚠️ No post ideas generated")
            return False

        # Select best post (first one for now)
        selected_post = post_ideas[0]

        # Create post content
        post_content = self.generator.create_post_content(selected_post)

        # Create approval request
        if self.config.require_approval:
            self._create_approval_request(post_content, selected_post)
        else:
            self._save_draft(post_content, selected_post)

        return True

    def _create_approval_request(self, post_content: str, post_data: Dict):
        """Create HITL approval request for LinkedIn post."""
        timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        filename = f"LINKEDIN_POST_{timestamp}.md"
        filepath = self.pending_approval / filename

        approval_content = f"""---
type: linkedin_post
post_type: {post_data.get('type', 'general')}
created: {datetime.now().isoformat()}
status: pending_approval
---

# LinkedIn Post Approval Required

## Post Type
{post_data.get('type', 'general').replace('_', ' ').title()}

## Post Content

```
{post_content}
```

## Preview

{post_content}

---

## To Approve & Post

**Option 1: Manual Posting (Recommended)**
1. Move this file to `/Approved` folder
2. Copy the post content above
3. Go to LinkedIn.com
4. Create new post and paste content
5. Review and publish!

**Option 2: Automatic Posting (If API configured)**
1. Move this file to `/Approved` folder
2. Orchestrator will post automatically

```bash
mv "{filename}" ../Approved/
```

## To Reject

Move this file to `/Rejected` folder

```bash
mv "{filename}" ../Rejected/
```

---

**Generated by LinkedIn Poster - Silver Tier**
**Document Requirement: "Automatically Post on LinkedIn about business to generate sales"**
"""

        filepath.write_text(approval_content, encoding='utf-8')
        self.logger.info(f"📋 Created LinkedIn post approval: {filename}")
        self.logger.info(f"✅ Review in: /Pending_Approval/{filename}")

    def _save_draft(self, post_content: str, post_data: Dict):
        """Save draft without approval."""
        timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        filename = f"DRAFT_{timestamp}.md"
        filepath = self.linkedin_drafts / filename

        draft_content = f"""---
type: linkedin_draft
created: {datetime.now().isoformat()}
---

# LinkedIn Post Draft

{post_content}

---
*Auto-generated by LinkedIn Poster*
"""

        filepath.write_text(draft_content, encoding='utf-8')
        self.logger.info(f"📝 Saved draft: {filename}")

    def post_approved_content(self, approval_file: Path) -> bool:
        """Post approved LinkedIn content (manual or API)."""
        try:
            content = approval_file.read_text(encoding='utf-8')

            # Extract post content
            post_content = self._extract_post_content(content)

            if not post_content:
                self.logger.error("❌ Could not extract post content from approval file")
                return False

            if self.config.posting_mode == 'api' and self.api_client:
                # API mode - post automatically
                self.logger.info("📤 Posting to LinkedIn via API...")
                success = self.api_client.post_to_linkedin(post_content)

                if success:
                    self.logger.info("✅ Post published successfully!")
                    return True
                else:
                    self.logger.error("❌ Failed to post to LinkedIn API")
                    self.logger.info("📋 Please post manually on LinkedIn.com")
                    return False
            else:
                # Manual mode - just log instructions
                self.logger.info("📱 Manual posting mode:")
                self.logger.info("1. Go to LinkedIn.com")
                self.logger.info("2. Create new post")
                self.logger.info("3. Copy content from approval file:")
                self.logger.info("")
                self.logger.info(f"   {post_content[:100]}...")
                self.logger.info("")
                self.logger.info("4. Publish!")

                return True

        except Exception as e:
            self.logger.error(f"❌ Error posting: {e}")
            return False

    def _extract_post_content(self, approval_content: str) -> str:
        """Extract post content from approval file."""
        # Look for content between ``` markers
        lines = approval_content.split('\n')
        in_content = False
        post_lines = []

        for line in lines:
            if line.strip() == '```' and not in_content:
                in_content = True
                continue
            elif line.strip() == '```' and in_content:
                break
            elif in_content:
                post_lines.append(line)

        return '\n'.join(post_lines).strip()


def main():
    """Entry point for LinkedIn poster."""
    print("=" * 70)
    print("📱 LinkedIn Poster - Silver Tier Integration")
    print("=" * 70)

    try:
        config = LinkedInConfig.from_env()
        poster = LinkedInPoster(config)

        print(f"Mode: {config.posting_mode.upper()}")
        print(f"Approval Required: {'Yes' if config.require_approval else 'No'}")
        print(f"Frequency: {config.post_frequency.title()}")
        print("=" * 70)

        # Generate weekly post
        success = poster.generate_weekly_post()

        if success:
            print("\n✅ LinkedIn post generated successfully!")
            print("📋 Check /Pending_Approval for review")
        else:
            print("\n⚠️ Could not generate post")

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
