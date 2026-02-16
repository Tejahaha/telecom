import re


# Telecom-specific abbreviation expansions
ABBREVIATIONS = {
    r"\bnt\b": "not",
    r"\bpls\b": "please",
    r"\bplz\b": "please",
    r"\bwrking\b": "working",
    r"\bbc\b": "because",
    r"\bacc\b": "account",
    r"\bprob\b": "problem",
    r"\bconn\b": "connection",
    r"\binternet\b": "internet",
    r"\bnet\b": "network",
    r"\basap\b": "as soon as possible",
    r"\btxt\b": "text",
    r"\bmsg\b": "message",
    r"\bphn\b": "phone",
    r"\bprepd\b": "prepaid",
    r"\bpostpd\b": "postpaid",
}

# Keyword synonyms — map informal terms to canonical tokens the model understands
SYNONYMS = {
    r"\bovercharged\b": "extra amount charged",
    r"\boverpaid\b": "extra amount paid",
    r"\brefund\b": "refund billing",
    r"\bdouble charged\b": "extra amount charged twice",
    r"\boverbilled\b": "extra amount charged billing",
    r"\bbuffering\b": "slow internet speed",
    r"\bcrawling\b": "very slow speed",
    r"\bthrottled\b": "speed reduced slow",
    r"\bcan't hear\b": "voice breaks call",
    r"\bcall cut\b": "call drop disconnected",
    r"\bcall died\b": "call drop disconnected",
    r"\bhangs up\b": "call drop disconnected",
    r"\bporting\b": "sim port transfer",
    r"\besim\b": "sim electronic",
    r"\btower down\b": "network outage",
    r"\bno bars\b": "no signal network",
    r"\bno service\b": "no network signal",
    r"\bsim delay\b": "sim issue delay",
    r"\bsim causing\b": "sim issue causing",
    r"\bsim problem\b": "sim issue problem",
    r"\bsim trouble\b": "sim issue trouble",
    r"\bsim malfunction\b": "sim issue not working",
    r"\boffline\b": "no network connectivity",
}


def preprocess_text(text: str) -> str:
    """
    Clean and normalize complaint text for better classification.
    Used during both training and inference for consistency.
    """
    # 1. Lowercase everything
    text = text.lower().strip()

    # 2. Expand abbreviations
    for pattern, replacement in ABBREVIATIONS.items():
        text = re.sub(pattern, replacement, text)

    # 3. Expand synonyms to inject canonical tokens
    for pattern, replacement in SYNONYMS.items():
        text = re.sub(pattern, replacement, text)

    # 4. Remove excessive punctuation but keep spaces and basic structure
    text = re.sub(r"[^\w\s]", " ", text)

    # 5. Collapse multiple spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text
