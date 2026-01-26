"""
CCR (Claude Code Router) availability checker.

User has CCR setup - we just need to verify availability and provide switching.
"""
import subprocess
from typing import Dict
import logging

logger = logging.getLogger(__name__)


def check_ccr_available() -> Dict[str, any]:
    """
    Check if 'ccr code' command is available.

    IMPORTANT: Command is 'ccr code' (NOT just 'ccr')

    Returns:
        dict with 'available' (bool) and 'version' (str or None)
    """
    try:
        # CRITICAL: Use 'ccr code' not just 'ccr'
        result = subprocess.run(
            ['ccr', 'code', '--version'],
            capture_output=True,
            text=True,
            timeout=5
        )

        if result.returncode == 0:
            logger.info(f"✅ CCR code available: {result.stdout.strip()}")
            return {
                'available': True,
                'version': result.stdout.strip()
            }
        else:
            logger.warning(f"⚠️ CCR code command failed: {result.stderr}")
            return {
                'available': False,
                'version': None
            }

    except FileNotFoundError:
        logger.warning("⚠️ CCR code not found in PATH")
        return {
            'available': False,
            'version': None
        }
    except subprocess.TimeoutExpired:
        logger.error("❌ CCR code command timed out")
        return {
            'available': False,
            'version': None
        }
    except Exception as e:
        logger.error(f"❌ CCR code check failed: {e}")
        return {
            'available': False,
            'version': None
        }
