#!/usr/bin/env python3
"""
Backward compatibility wrapper for LinkedIn poster
"""

import sys
from ai_employee.integrations.linkedin import LinkedInConfig, LinkedInPoster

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
