def assign_priority(text: str, category):
    text_lower = text.lower()

    # ── HIGH priority keywords ──────────────────────────────
    high_keywords = [
        "emergency", "not working at all", "urgent", "immediately",
        "broken", "dead", "outage", "blocked", "completely",
        "asap", "critical", "zero", "can't make", "can't receive",
        "no service at all", "totally down", "dangerous",
    ]
    for kw in high_keywords:
        if kw in text_lower:
            return "HIGH"

    # ── Multi-category complaints are higher priority ───────
    if isinstance(category, list) and len(category) >= 2:
        return "MEDIUM"

    # ── Category-based priority ─────────────────────────────
    primary = category[0] if isinstance(category, list) and category else category

    high_categories = ["Network"]
    medium_categories = ["Billing", "Call Drop", "Data Speed"]

    if primary in high_categories:
        return "MEDIUM"

    if primary in medium_categories:
        return "MEDIUM"

    return "LOW"
