CRITICAL_KEYWORDS = ["domestic violence", "arrest", "locked out now", "eviction today"]
HIGH_RISK_KEYWORDS = ["eviction notice", "salary not paid", "harassment"]

def detect_risk_level(query):
    q = query.lower()
    for kw in CRITICAL_KEYWORDS:
        if kw in q:
            if "domestic violence" in q:
                return "critical", "⚠️ Domestic violence detected. Your safety is priority.", "181 (Women Helpline)"
            elif "arrest" in q:
                return "critical", "⚠️ You mentioned arrest. You have the right to remain silent.", "15100 (NALSA)"
            return "critical", "⚠️ Immediate legal action may be needed.", "15100"
    for kw in HIGH_RISK_KEYWORDS:
        if kw in q:
            return "high", "⚠️ This matter has legal deadlines. Consult a lawyer soon.", "14454 (Nyaya Bandhu)"
    return "low", "", ""

def extract_urgency_entities(query):
    import re
    dates = re.findall(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|today|tomorrow', query, re.IGNORECASE)
    return dates