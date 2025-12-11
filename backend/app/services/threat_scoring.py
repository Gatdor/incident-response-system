# app/services/threat_scoring.py
def calculate_threat_score(
    incident_type: str,
    description: str = "",
    keywords: list = None,
    location: tuple = None
) -> float:
    score = 50.0  # baseline

    type_boosts = {
        "fire": 30,
        "flood": 25,
        "violent_crime": 40,
        "traffic_accident": 20,
        "medical_emergency": 35,
    }
    score += type_boosts.get(incident_type, 10)

    keyword_boosts = {
        "gun": 30, "shooting": 40, "fire": 25, "trapped": 20, "injured": 15
    }
    if keywords:
        for kw in keywords:
            score += keyword_boosts.get(kw.lower(), 0)

    # Population density boost (future PostGIS integration)
    if location:
        # Example: higher score near city center
        lat, lon = location
        if 1.29 < lat < 1.31 and 103.84 < lon < 103.86:  # Singapore CBD
            score += 15

    return min(100.0, score)