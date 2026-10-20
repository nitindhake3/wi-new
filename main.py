import argparse
import sys
from datetime import datetime
from pathlib import Path
import pytz

from config import AppConfig, ConfigValidationError
from auth import setup_auth, is_auth_valid
from form_handler import FormHandler
from scheduler import FormScheduler, LAST_SUBMITTED_FILE
from logger import get_logger, setup_logger

logger = setup_logger("main")

def is_today_already_submitted(tz_str: str) -> bool:
    """Checks if the form was already submitted today."""
    if not LAST_SUBMITTED_FILE.exists():
        return False
    today_str = datetime.now(pytz.timezone(tz_str)).strftime("%Y-%m-%d")
    try:
        with open(LAST_SUBMITTED_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
        return content == today_str
    except Exception:
        return False

def mark_today_submitted(tz_str: str) -> None:
    """Records today's date in last_submitted_date.txt."""
    today_str = datetime.now(pytz.timezone(tz_str)).strftime("%Y-%m-%d")
    try:
        LAST_SUBMITTED_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LAST_SUBMITTED_FILE, "w", encoding="utf-8") as f:
            f.write(today_str)
        logger.info(f"Recorded submission date '{today_str}' in {LAST_SUBMITTED_FILE}.")
    except Exception as e:
        logger.error(f"Failed to record submission date: {e}")

def main():
    parser = argparse.ArgumentParser(
        description="Google Form Auto-Fill Bot with Playwright & APScheduler",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --setup-auth     # Open browser to log in and create auth.json
  python main.py --run-now        # Test submit the form immediately
  python main.py --run-now --weekday-only # Submit only Monday-Friday (skip weekends)
  python main.py                  # Start daily scheduler daemon
        """
    )

    parser.add_argument(
        "--setup-auth",
        action="store_true",
        help="Launch interactive browser to log into Google Account (@kalvium.community) and save session to auth.json"
    )

    parser.add_argument(
        "--run-now",
        action="store_true",
        help="Submit the form immediately once, skipping the scheduler"
    )

    parser.add_argument(
        "--weekday-only",
        action="store_true",
        help="Only submit if today is a weekday (Monday to Friday); skips weekends gracefully"
    )

    parser.add_argument(
        "--force",
        action="store_true",
        help="Force submission even if today is already recorded as submitted"
    )

    parser.add_argument(
        "--config",
        default="config.json",
        help="Path to configuration file (default: config.json)"
    )

    args = parser.parse_args()

    # Mode 1: Interactive Authentication Setup
    if args.setup_auth:
        try:
            cfg = AppConfig(args.config)
            target = cfg.form_url if cfg.form_url.startswith("http") else "https://accounts.google.com"
        except Exception:
            target = "https://accounts.google.com"

        success = setup_auth(target_url=target)
        sys.exit(0 if success else 1)

    # Load and validate configuration
    try:
        config = AppConfig(args.config)
    except ConfigValidationError as e:
        logger.error(f"Configuration error: {e}")
        print(f"\n[ERROR] Configuration error: {e}\n")
        sys.exit(1)

    # Check authentication session presence
    if not is_auth_valid():
        logger.error("Authentication file 'auth.json' is missing or invalid.")
        print("\n" + "=" * 70)
        print("[ERROR] Authentication session ('auth.json') not found or expired!")
        print("Please run the one-time authentication setup locally on your machine:")
        print("    python main.py --setup-auth")
        print("Then generate your secret by running:")
        print("    python print_secret.py")
        print("And copy the output to your 'AUTH_JSON' secret in GitHub Repository Secrets.")
        print("=" * 70 + "\n")
        sys.exit(1)

    # Mode 2: Immediate Execution (--run-now)
    if args.run_now:
        tz = pytz.timezone(config.timezone_str)
        now = datetime.now(tz)
        today_str = now.strftime("%Y-%m-%d")

        # Check weekday-only constraint (Monday=0, Tuesday=1, Wednesday=2, Thursday=3, Friday=4, Saturday=5, Sunday=6)
        if args.weekday_only and now.weekday() >= 5:
            day_name = now.strftime("%A")
            logger.info(f"Today ({day_name}, {today_str}) is a weekend. Form submission skipped (--weekday-only is set).")
            print(f"[INFO] Today ({day_name}) is a weekend. Form submission skipped.")
            sys.exit(0)

        # Check if already submitted today (prevent duplicate submissions)
        if not args.force and is_today_already_submitted(config.timezone_str):
            logger.info(f"Form has already been submitted today ({today_str}). Skipping duplicate submission. Use --force to override.")
            print(f"[INFO] Form was already submitted today ({today_str}). Skipping duplicate submission. (Use --force to override)")
            sys.exit(0)

        logger.info("Executing immediate form submission (--run-now)...")
        handler = FormHandler(config)
        success = handler.submit_form_with_retry(max_retries=3)
        if success:
            mark_today_submitted(config.timezone_str)
            logger.info("Immediate form submission completed successfully!")
            sys.exit(0)
        else:
            logger.error("Immediate form submission failed.")
            sys.exit(1)

    # Mode 3: Default Daily Scheduler Mode
    logger.info("Starting Google Form Auto-Fill Scheduler...")
    scheduler = FormScheduler(config)
    scheduler.start()

if __name__ == "__main__":
    main()
