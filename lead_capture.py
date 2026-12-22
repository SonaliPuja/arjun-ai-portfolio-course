"""Send a voluntary inquiry to a configured, authenticated webhook."""
import os
from datetime import datetime, timezone
import requests


def send_lead(name, company, interest, contact):
    url = os.environ["N8N_WEBHOOK_URL"]
    secret = os.environ["N8N_SECRET"]
    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "name": name,
        "company": company,
        "interest": interest,
        "contact": contact
    }
    headers = {"X-Portfolio-Secret": secret}
    response = requests.post(
        url, json=payload, headers=headers, timeout=30
    )
    return 200 <= response.status_code < 300
