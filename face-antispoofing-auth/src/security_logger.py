"""
security_logger.py
-------------------
Logs every authentication attempt (granted or denied) with a timestamp
and reason to a CSV file. This is what gives the project its
"cybersecurity" framing rather than just being a computer-vision demo:
a real access-control system has to record who tried to get in, when,
and why they were rejected.
"""

import csv
import os
from datetime import datetime


class SecurityLogger:
    def __init__(self, log_path: str):
        self.log_path = log_path
        os.makedirs(os.path.dirname(log_path) or ".", exist_ok=True)
        self._ensure_header()

    def _ensure_header(self):
        if not os.path.isfile(self.log_path):
            with open(self.log_path, mode="w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["timestamp", "status", "reason"])

    def log(self, status: str, reason: str):
        """status should be 'GRANTED' or 'DENIED'."""
        with open(self.log_path, mode="a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), status, reason])

    def read_all(self):
        """Returns all logged rows (excluding header) as a list of dicts.
        Useful for a future dashboard or summary report."""
        if not os.path.isfile(self.log_path):
            return []
        with open(self.log_path, mode="r", newline="") as f:
            reader = csv.DictReader(f)
            return list(reader)
