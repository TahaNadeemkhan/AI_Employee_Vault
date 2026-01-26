"""
Facebook Integration Handler - Gold Tier Social Expansion
Handles Facebook posting, page management, and content generation.
"""

import os
import logging
import requests
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class FacebookPost:
    """Represents a Facebook post."""
    message: str
    link: Optional[str] = None
    image_path: Optional[str] = None
    scheduled_time: Optional[datetime] = None


@dataclass
class FacebookPostResult:
    """Result of a Facebook post operation."""
    success: bool
    post_id: Optional[str] = None
    error_message: Optional[str] = None
    post_url: Optional[str] = None


class FacebookHandler:
    """
    Handles Facebook API integration for the AI Employee.

    Gold Tier Feature: Automates Facebook posting with HITL approval workflow.

    Features:
    - Post to Facebook Pages
    - Generate post content from vault files
    - Support for text, images, and links
    - HITL approval workflow integration
    - Activity logging and analytics
    """

    API_VERSION = "v18.0"
    BASE_URL = "https://graph.facebook.com"

    def __init__(self, vault_path: Path, page_access_token: Optional[str] = None):
        """
        Initialize Facebook handler.

        Args:
            vault_path: Path to vault directory
            page_access_token: Facebook Page Access Token (from env if None)
        """
        self.vault_path = Path(vault_path)
        self.page_access_token = page_access_token or os.getenv('FACEBOOK_PAGE_ACCESS_TOKEN')
        self.page_id = os.getenv('FACEBOOK_PAGE_ID')

        if not self.page_access_token:
            logger.warning("Facebook Page Access Token not configured")
        if not self.page_id:
            logger.warning("Facebook Page ID not configured")

    def is_configured(self) -> bool:
        """Check if Facebook integration is properly configured."""
        return bool(self.page_access_token and self.page_id)

    def post_to_page(
        self,
        message: str,
        link: Optional[str] = None,
        image_path: Optional[str] = None
    ) -> FacebookPostResult:
        """
        Post content to Facebook Page.

        Args:
            message: Post text content
            link: Optional URL to share
            image_path: Optional path to image file

        Returns:
            FacebookPostResult with success status and post details
        """
        if not self.is_configured():
            return FacebookPostResult(
                success=False,
                error_message="Facebook not configured (missing token or page ID)"
            )

        try:
            # Build API endpoint
            endpoint = f"{self.BASE_URL}/{self.API_VERSION}/{self.page_id}/feed"

            # Prepare post data
            data = {
                'message': message,
                'access_token': self.page_access_token
            }

            if link:
                data['link'] = link

            # Make API request
            if image_path and Path(image_path).exists():
                # Post with photo
                photo_endpoint = f"{self.BASE_URL}/{self.API_VERSION}/{self.page_id}/photos"
                with open(image_path, 'rb') as img:
                    files = {'source': img}
                    photo_data = {
                        'message': message,
                        'access_token': self.page_access_token
                    }
                    response = requests.post(photo_endpoint, data=photo_data, files=files)
            else:
                # Post text/link only
                response = requests.post(endpoint, data=data)

            response.raise_for_status()
            result_data = response.json()

            post_id = result_data.get('id')
            post_url = f"https://www.facebook.com/{post_id}" if post_id else None

            logger.info(f"Posted to Facebook successfully. Post ID: {post_id}")

            return FacebookPostResult(
                success=True,
                post_id=post_id,
                post_url=post_url
            )

        except requests.exceptions.RequestException as e:
            error_msg = f"Facebook API error: {str(e)}"
            logger.error(error_msg)
            return FacebookPostResult(
                success=False,
                error_message=error_msg
            )
        except Exception as e:
            error_msg = f"Unexpected error posting to Facebook: {str(e)}"
            logger.error(error_msg)
            return FacebookPostResult(
                success=False,
                error_message=error_msg
            )

    def get_page_insights(self, days_back: int = 7) -> Dict:
        """
        Get Facebook Page insights and analytics.

        Args:
            days_back: Number of days to retrieve insights for

        Returns:
            Dictionary with page metrics
        """
        if not self.is_configured():
            return {"error": "Facebook not configured"}

        try:
            endpoint = f"{self.BASE_URL}/{self.API_VERSION}/{self.page_id}/insights"
            params = {
                'metric': 'page_impressions,page_engaged_users,page_post_engagements',
                'period': 'day',
                'access_token': self.page_access_token
            }

            response = requests.get(endpoint, params=params)
            response.raise_for_status()

            data = response.json()

            # Parse insights
            insights = {}
            for item in data.get('data', []):
                metric_name = item.get('name')
                values = item.get('values', [])
                if values:
                    insights[metric_name] = values[-1].get('value', 0)

            return insights

        except Exception as e:
            logger.error(f"Error fetching Facebook insights: {e}")
            return {"error": str(e)}

    def generate_post_from_content(self, content: str, style: str = "professional") -> str:
        """
        Generate Facebook post content from vault file content.

        Args:
            content: Raw content from vault file
            style: Post style (professional, casual, inspirational)

        Returns:
            Formatted Facebook post text
        """
        # Extract key points from content
        lines = [line.strip() for line in content.split('\n') if line.strip()]

        if style == "professional":
            # Professional business update
            post = f"📊 Business Update\n\n{lines[0] if lines else 'Update'}\n\n"
            post += "Key highlights:\n"
            for line in lines[1:4]:
                if line and not line.startswith('#'):
                    post += f"✓ {line}\n"
            post += "\n#Business #Productivity #Automation"

        elif style == "casual":
            # Casual storytelling
            post = f"Hey everyone! 👋\n\n{lines[0] if lines else 'Quick update'}\n\n"
            if len(lines) > 1:
                post += f"{lines[1]}\n\n"
            post += "What are you working on this week?\n\n#Community #Growth"

        elif style == "inspirational":
            # Inspirational/motivational
            post = f"💡 Insight of the Day\n\n{lines[0] if lines else 'Stay focused'}\n\n"
            post += "Remember: Small consistent steps lead to big results.\n\n"
            post += "#Motivation #Success #GrowthMindset"

        else:
            # Default simple post
            post = '\n'.join(lines[:5])

        return post

    def create_approval_request(
        self,
        post_content: str,
        post_variations: Optional[List[str]] = None
    ) -> Path:
        """
        Create a Facebook post approval request file.

        Args:
            post_content: Main post content
            post_variations: Optional list of alternative versions

        Returns:
            Path to created approval file
        """
        pending_approval_dir = self.vault_path / "Pending_Approval"
        pending_approval_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        filename = f"FACEBOOK_POST_{timestamp}.md"
        filepath = pending_approval_dir / filename

        # Create approval request content
        approval_content = f"""---
type: facebook_post
created: {datetime.now().isoformat()}
status: pending_approval
platform: Facebook
---

# Facebook Post Approval Request

## Main Post
{post_content}

---

"""

        if post_variations:
            approval_content += "## Alternative Versions\n\n"
            for i, variation in enumerate(post_variations, 1):
                approval_content += f"### Option {i}\n{variation}\n\n---\n\n"

        approval_content += """## Instructions

**To Approve:**
1. Edit this file to select your preferred version (or modify the main post)
2. Move this file to `Approved/` folder

**To Reject:**
- Move this file to `Rejected/` folder

---

*🔥 Gold Tier Feature: Facebook Integration with HITL Approval*
"""

        filepath.write_text(approval_content, encoding='utf-8')
        logger.info(f"Created Facebook post approval request: {filepath}")

        return filepath

    def generate_summary_report(self, days_back: int = 7) -> str:
        """
        Generate a summary report of Facebook activity.

        Args:
            days_back: Number of days to analyze

        Returns:
            Formatted markdown report
        """
        insights = self.get_page_insights(days_back=days_back)

        report = f"""# Facebook Activity Summary
**Period:** Last {days_back} days
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Page Metrics
"""

        if 'error' in insights:
            report += f"\n⚠️ Could not retrieve insights: {insights['error']}\n"
        else:
            report += f"- **Page Impressions:** {insights.get('page_impressions', 'N/A'):,}\n"
            report += f"- **Engaged Users:** {insights.get('page_engaged_users', 'N/A'):,}\n"
            report += f"- **Post Engagements:** {insights.get('page_post_engagements', 'N/A'):,}\n"

        report += f"\n## Configuration Status\n"
        report += f"- **Configured:** {'✅ Yes' if self.is_configured() else '❌ No'}\n"
        report += f"- **Page ID:** {self.page_id or 'Not set'}\n"
        report += f"- **Token Status:** {'✅ Set' if self.page_access_token else '❌ Missing'}\n"

        report += f"\n---\n*Generated by Facebook Handler*\n"

        return report


def main():
    """Test the Facebook handler."""
    from pathlib import Path

    vault_path = Path(__file__).parent.parent.parent.parent / "vault"
    handler = FacebookHandler(vault_path)

    print("=" * 70)
    print("FACEBOOK HANDLER TEST")
    print("=" * 70)
    print(f"\nConfiguration Status: {'✅ Configured' if handler.is_configured() else '❌ Not Configured'}")

    if handler.is_configured():
        print(f"Page ID: {handler.page_id}")

        # Generate sample post
        sample_content = """Exciting milestone reached!

Our AI Employee system just processed its 100th task automatically.
This represents a 75% reduction in manual work.
Key achievement: 24/7 automated business operations."""

        print("\n" + "=" * 70)
        print("SAMPLE POST GENERATION")
        print("=" * 70)

        for style in ["professional", "casual", "inspirational"]:
            print(f"\n### {style.upper()} STYLE ###")
            post = handler.generate_post_from_content(sample_content, style=style)
            print(post)

        # Generate summary
        print("\n" + "=" * 70)
        print("ACTIVITY SUMMARY")
        print("=" * 70)
        print(handler.generate_summary_report())
    else:
        print("\n⚠️ Facebook not configured. Set these environment variables:")
        print("   - FACEBOOK_PAGE_ACCESS_TOKEN")
        print("   - FACEBOOK_PAGE_ID")
        print("\nSee: https://developers.facebook.com/docs/pages/access-tokens")


if __name__ == "__main__":
    main()
