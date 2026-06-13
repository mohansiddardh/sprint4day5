import os
import json
import re

KEYWORDS_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), "data", "keywords.json"))

DEFAULT_KEYWORDS = {
    "desktop": ["calculator", "notepad", "calendar", "vs code", "explorer", "outlook", "chrome", "youtube", "desktop", "run automation", "open"],
    "media": ["play", "pause", "stop", "volume", "mute", "unmute", "song", "music", "video", "media", "audio"],
    "navigation": ["forward", "backward", "left", "right", "move", "go to", "navigate", "robot", "turn", "direction"]
}

def load_keywords():
    try:
        if os.path.exists(KEYWORDS_FILE):
            with open(KEYWORDS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading keywords.json: {e}")
    return DEFAULT_KEYWORDS

def classify_command(command_text):
    if not command_text or not isinstance(command_text, str):
        return "unknown", 0.0

    # Normalize text
    text = command_text.lower().strip()
    words = re.findall(r'\b\w+\b', text)
    if not words:
        return "unknown", 0.0

    keywords_map = load_keywords()
    matches = {domain: 0 for domain in keywords_map}

    # Count matching keywords (including multi-word keywords)
    for domain, keywords in keywords_map.items():
        for kw in keywords:
            kw_clean = kw.lower().strip()
            # If keyword is multiple words, check if it's in text
            if " " in kw_clean:
                if kw_clean in text:
                    # Treat multi-word match as 2 keyword matches to give higher weight
                    matches[domain] += 2
            else:
                # Direct word match
                matches[domain] += words.count(kw_clean)

    # Find domain with highest matches
    best_domain = "unknown"
    max_matches = 0

    for domain, count in matches.items():
        if count > max_matches:
            max_matches = count
            best_domain = domain

    if max_matches == 0:
        return "unknown", 0.0

    # Compute a raw confidence score between 0.0 and 1.0
    # Base confidence is 0.75 for having a match, plus scaling based on number of matches
    raw_confidence = 0.70 + min(0.30, max_matches * 0.10)
    return best_domain, min(1.0, raw_confidence)
