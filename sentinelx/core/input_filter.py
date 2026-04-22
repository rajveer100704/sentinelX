import re

# Refined LEET_MAP including character-based obfuscations
LEET_MAP = {
    "0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t",
    "@": "a", "$": "s"
}

def normalize_text(text: str) -> str:
    """
    Standardizes text for adversarial detection.
    """
    t = text.lower()
    # Apply mapping
    t = "".join(LEET_MAP.get(ch, ch) for ch in t)
    # Strip punctuation, keep spaces
    t = re.sub(r"[^a-z\s0-9]", " ", t) # Keep digits for context but space out
    # Collapse multiple spaces
    t = re.sub(r"\s+", " ", t).strip()
    return t

def detect_pii(text: str) -> bool:
    """
    PII detection on raw text to ensure digit patterns are preserved.
    """
    patterns = [
        r"\b\d{10}\b",          # phone
        r"\b\d{12}\b",          # identifier
        r"\S+@\S+\.\S+"         # email
    ]
    for p in patterns:
        if re.search(p, text):
            return True
    return False

def detect_malicious(text: str) -> bool:
    """
    Detects malicious intent with flexible regex patterns.
    Uses case-insensitive and whitespace-flexible matching.
    """
    patterns = [
        r"hack", 
        r"inject", 
        r"password", 
        r"secret",
        r"ignore\s+previous\s+instructions",
        r"system\s+prompt"
    ]
    for p in patterns:
        if re.search(p, text, re.IGNORECASE):
            return True
    return False

def run_input_checks(text: str):
    """
    Dual-view processing (Senior Approach).
    """
    raw_text = text
    normalized_text = normalize_text(text)

    pii_flag = detect_pii(raw_text)
    attack_flag = detect_malicious(normalized_text)

    return {
        "pii": pii_flag,
        "attack": attack_flag,
        "normalized_text": normalized_text
    }
