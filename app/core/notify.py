from __future__ import annotations
import os
import json
import sys
from typing import Optional

class Notifier:
    def __init__(self):
        self.slack_webhook = os.environ.get("SLACK_WEBHOOK_URL")

    def _emit(self, level: str, message: str):
        # For now, just print; in CI this shows in logs. Extend to Slack/SNS if configured.
        print(f"[{level}] {message}")
    # Slack optional: to enable, install requests and set SLACK_WEBHOOK_URL
    # if self.slack_webhook:
    #     try:
    #         import requests  # optional local use
    #         requests.post(self.slack_webhook, json={"text": message}, timeout=5)
    #     except Exception:
    #         pass

    def notify_success(self, run):
        self._emit("SUCCESS", f"Pipeline {run.id} succeeded")

    def notify_failure(self, run):
        self._emit("FAILURE", f"Pipeline {run.id} failed. Last logs: {run.logs[-3:]} ")
