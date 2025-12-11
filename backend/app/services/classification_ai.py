# app/services/classification_ai.py
async def classify_incident(text: str) -> dict:
    # Placeholder — replace with real LLM call later
    text = text.lower()

    mapping = {
        "fire": "fire",
        "flood": "flood",
        "accident": "traffic_accident",
        "gunshot": "violent_crime",
        "shooting": "violent_crime",
        "medical": "medical_emergency",
        "heart attack": "medical_emergency",
        "robbery": "violent_crime",
    }

    for keyword, inc_type in mapping.items():
        if keyword in text:
            return {
                "type": inc_type,
                "confidence": 0.95,
                "keywords": [keyword]
            }

    return {
        "type": "other",
        "confidence": 0.6,
        "keywords": []
    }