def calculate_score(query, sources, domain):
    score = 3.0
    q = query.lower()
    if "written agreement" in q:
        score += 1
    if "not paid rent" in q:
        score -= 1
    score = max(1, min(5, score))
    if score >= 4.5:
        status, color, advice = "Very Strong", "#22c55e", "You have strong legal protections."
    elif score >= 3.5:
        status, color, advice = "Moderately Strong", "#84cc16", "Your position is reasonable."
    elif score >= 2.5:
        status, color, advice = "Neutral", "#eab308", "Your case depends on evidence."
    else:
        status, color, advice = "Weak", "#ef4444", "Seek immediate legal help."
    return {"score": round(score,1), "status": status, "color": color, "advice": advice}

def display_scorecard(data):
    stars = "⭐" * int(data["score"]) + "☆" * (5 - int(data["score"]))
    return f"""
    <div style="background: rgba(30,41,59,0.6); backdrop-filter: blur(12px); border: 1px solid rgba(245,158,11,0.3); border-radius: 1rem; padding: 1rem; margin: 1rem 0;">
        <h4 style="margin: 0 0 0.5rem 0; color: #fbbf24;">📊 Legal Health Scorecard</h4>
        <div style="font-size: 1.5rem;">{stars}</div>
        <p><strong>Score:</strong> {data['score']}/5 – <span style="color: {data['color']};">{data['status']}</span></p>
        <p>{data['advice']}</p>
    </div>
    """