EMOTION_KEYWORDS = {
    "frustrated": ["frustrated", "annoyed", "fed up"],
    "scared": ["scared", "terrified", "afraid", "worried"],
    "angry": ["angry", "mad", "furious"],
    "sad": ["sad", "depressed", "hopeless"],
    "confused": ["confused", "don't understand"]
}
SUPPORTIVE = {
    "frustrated": "I hear your frustration. Let's break this down simply.",
    "scared": "I understand you're scared. You're not alone.",
    "angry": "It's understandable to be angry. Let's focus on what you can do.",
    "sad": "I'm sorry you're going through this.",
    "confused": "Legal language can be confusing. I'll explain in plain words.",
    "default": "Thank you for sharing your situation."
}

def detect_emotion(query):
    q = query.lower()
    for emo, words in EMOTION_KEYWORDS.items():
        if any(w in q for w in words):
            return emo, SUPPORTIVE[emo]
    return "default", SUPPORTIVE["default"]

def tailor_response(answer, emotion):
    prefix = SUPPORTIVE.get(emotion, SUPPORTIVE["default"])
    return f"{prefix}\n\n{answer}"