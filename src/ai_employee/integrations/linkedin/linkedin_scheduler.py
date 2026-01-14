#!/usr/bin/env python3
"""
LinkedIn Scheduler - Runs weekly to generate LinkedIn posts
Integrates with Silver Tier orchestrator HITL workflow
"""

import sys
import schedule
import time
import logging
from pathlib import Path
from datetime import datetime
from ai_employee.integrations.linkedin.linkedin_poster import LinkedInPoster, LinkedInConfig


def setup_logging():
    """Setup logging for scheduler."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(
                Path.cwd() / 'Logs' / f'linkedin_scheduler_{datetime.now().strftime("%Y-%m-%d")}.log'
            )
        ]
    )
    return logging.getLogger('LinkedInScheduler')


def generate_post_job():
    """Job to generate LinkedIn post."""
    logger = logging.getLogger('LinkedInScheduler')
    logger.info("🔄 Running scheduled LinkedIn post generation...")

    try:
        config = LinkedInConfig.from_env()
        poster = LinkedInPoster(config)

        success = poster.generate_weekly_post()

        if success:
            logger.info("✅ LinkedIn post generated and queued for approval")
        else:
            logger.warning("⚠️ Failed to generate LinkedIn post")

    except Exception as e:
        logger.error(f"❌ Error in LinkedIn scheduler: {e}", exc_info=True)


def main():
    """Main scheduler loop."""
    logger = setup_logging()

    print("=" * 70)
    print("📅 LinkedIn Scheduler - Weekly Post Generator")
    print("=" * 70)
    print("Schedule: Every Monday at 9:00 AM")
    print("Press Ctrl+C to stop")
    print("=" * 70)

    # Schedule weekly post generation
    schedule.every().monday.at("09:00").do(generate_post_job)

    # Also allow immediate generation
    print("\n🔄 Generating initial post...")
    generate_post_job()

    logger.info("Scheduler started. Waiting for scheduled tasks...")

    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user")
        print("\n👋 Scheduler stopped")


if __name__ == "__main__":
    main()
