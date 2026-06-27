"""
view_log_summary.py
--------------------
Standalone utility to summarize the authentication log
(logs/spoof_log.csv). Run this after a few sessions to see a quick
breakdown of granted vs. denied attempts - useful for demos/reports.

Run with:  python view_log_summary.py
"""

import os
from collections import Counter

from src.security_logger import SecurityLogger
from src.config import LOG_FILE


def main():
    logger = SecurityLogger(LOG_FILE)
    rows = logger.read_all()

    if not rows:
        print("No log entries yet. Run `python -m src.main` first to generate some.")
        return

    status_counts = Counter(row["status"] for row in rows)
    denial_reason_counts = Counter(
        row["reason"] for row in rows if row["status"] == "DENIED"
    )

    print("=" * 50)
    print(f" Security Log Summary  ({os.path.abspath(LOG_FILE)})")
    print("=" * 50)
    print(f"Total attempts: {len(rows)}")
    for status, count in status_counts.items():
        print(f"  {status}: {count}")

    print("\nDenial reasons breakdown:")
    if denial_reason_counts:
        for reason, count in denial_reason_counts.items():
            print(f"  - {reason}: {count}")
    else:
        print("  (no denied attempts logged yet)")

    print("\nMost recent 5 attempts:")
    for row in rows[-5:]:
        print(f"  [{row['timestamp']}] {row['status']} - {row['reason']}")


if __name__ == "__main__":
    main()
