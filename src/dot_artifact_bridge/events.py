"""Portable MCP Events building blocks; not a network listener or subscription server.

Only published record metadata leaves the Bridge. The caller must enforce authorization,
persist outbox/subscriptions transactionally and verify the webhook destination.
"""
import base64
import hashlib
import hmac
import json
import re
from datetime import datetime, timezone

EVENT_NAME = "bridge.feedback.published"
ID_PATTERN = r"^[a-f0-9]{64}$"
PROJECT_PATTERN = r"^[a-z][a-z0-9-]{0,79}$"


def event_definition():
    project = {"type": "string", "pattern": PROJECT_PATTERN}
    return {
        "name": EVENT_NAME,
        "description": "A validated feedback record became available in a Bridge project.",
        "delivery": ["webhook"],
        "inputSchema": {
            "type": "object", "properties": {"project": project},
            "required": ["project"], "additionalProperties": False,
        },
        "payloadSchema": {
            "type": "object",
            "properties": {"project": project, "record_id": {"type": "string", "pattern": ID_PATTERN},
                           "publication_seq": {"type": "integer", "minimum": 1}},
            "required": ["project", "record_id", "publication_seq"], "additionalProperties": False,
        },
    }


def feedback_event(record):
    if record.get("kind") != "session_summary" or record.get("status") != "approved":
        raise ValueError("only approved session summaries can trigger feedback events")
    project, record_id, seq = (record[k] for k in ("project", "id", "publication_seq"))
    if not isinstance(project, str) or not re.fullmatch(PROJECT_PATTERN, project):
        raise ValueError("invalid project")
    if not isinstance(record_id, str) or not re.fullmatch(ID_PATTERN, record_id):
        raise ValueError("invalid record ID")
    if type(seq) is not int or seq < 1:
        raise ValueError("invalid publication sequence")
    occurred = datetime.fromisoformat(record["reviewed_at"])
    if occurred.tzinfo is None:
        raise ValueError("timezone required")
    identity = json.dumps([EVENT_NAME, project, record_id, seq], separators=(",", ":"))
    return {"eventId": "evt_" + hashlib.sha256(identity.encode()).hexdigest(),
            "name": EVENT_NAME, "timestamp": occurred.astimezone(timezone.utc).isoformat(),
            "data": {"project": project, "record_id": record_id, "publication_seq": seq},
            "cursor": None}


def signed_webhook(event, subscription_id, secret, signed_at):
    """Build exact body bytes and signature headers, without performing network IO."""
    if not isinstance(secret, str) or not secret.startswith("whsec_"):
        raise ValueError("invalid signing secret")
    key = base64.b64decode(secret[6:], validate=True)
    if not 24 <= len(key) <= 64:
        raise ValueError("invalid signing key length")
    if type(signed_at) is not int or signed_at < 0:
        raise ValueError("invalid signing timestamp")
    event_id = event["eventId"]
    if not isinstance(event_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", event_id):
        raise ValueError("invalid webhook ID")
    if not isinstance(subscription_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", subscription_id):
        raise ValueError("invalid subscription ID")
    body = json.dumps(event, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
    if len(body) > 256 * 1024:
        raise ValueError("event too large")
    signed = f"{event_id}.{signed_at}.".encode() + body
    signature = base64.b64encode(hmac.digest(key, signed, "sha256")).decode()
    return body, {"Content-Type": "application/json", "webhook-id": event_id,
                  "webhook-timestamp": str(signed_at), "webhook-signature": "v1," + signature,
                  "X-MCP-Subscription-Id": subscription_id}
