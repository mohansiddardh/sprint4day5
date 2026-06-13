import uuid
from datetime import datetime
import re

def build_payload(command_text, domain, confidence, session_id=None, parameters=None):
    if session_id is None:
        session_id = str(uuid.uuid4())
    if parameters is None:
        parameters = {}
        
    return {
        "session_id": session_id,
        "command": command_text,
        "domain": domain,
        "confidence": float(confidence),
        "timestamp": datetime.now().isoformat(),
        "parameters": parameters
    }

def validate_payload(payload):
    if not isinstance(payload, dict):
        return False, "Payload must be a JSON object (dictionary)"

    required_fields = ["session_id", "command", "domain", "confidence", "timestamp", "parameters"]
    for field in required_fields:
        if field not in payload:
            return False, f"Missing required field: {field}"

    if not isinstance(payload["session_id"], str) or not payload["session_id"].strip():
        return False, "session_id must be a non-empty string"

    if not isinstance(payload["command"], str) or not payload["command"].strip():
        return False, "command must be a non-empty string"

    valid_domains = ["desktop", "media", "navigation", "unknown"]
    if payload["domain"] not in valid_domains:
        return False, f"Invalid domain: {payload['domain']}. Must be one of {valid_domains}"

    try:
        conf = float(payload["confidence"])
        if not (0.0 <= conf <= 1.0):
            return False, "confidence must be between 0.0 and 1.0"
    except (ValueError, TypeError):
        return False, "confidence must be a float"

    # Validate ISO 8601 timestamp format roughly
    ts = payload["timestamp"]
    if not isinstance(ts, str):
        return False, "timestamp must be a string"
    try:
        # standard ISO 8601 validation
        datetime.fromisoformat(ts)
    except ValueError:
        return False, "timestamp must be a valid ISO 8601 format"

    if not isinstance(payload["parameters"], dict):
        return False, "parameters must be a dictionary"

    return True, "Valid Schema"
