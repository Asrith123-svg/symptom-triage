RED_FLAG_PATTERNS = [
    {
        "name": "possible cardiac event",
        "any_of": ["chest pain", "chest tightness", "chest pressure", "tight chest"],
    },
    {
        "name": "possible stroke",
        "any_of": ["face drooping", "face droop", "arm weakness", "slurred speech"],
    },
    {
        "name": "severe bleeding",
        "any_of": ["heavy bleeding", "vomiting blood", "vomited blood"],
    },
]


def find_red_flags(symptom_names: list[str]) -> list[str]:
    names = {n.lower().strip() for n in symptom_names}
    return [p["name"] for p in RED_FLAG_PATTERNS if names & set(p["any_of"])]


REQUIRED_CASE_FIELDS = ["age", "sex", "complaint"]


def check_completeness(case: dict) -> tuple[float, list[str]]:
    missing = []

    for field in REQUIRED_CASE_FIELDS:
        if case.get(field) in (None, ""):
            missing.append(field)

    symptoms = case.get("symptoms", [])
    if not symptoms:
        missing.append("symptoms")
    else:
        for s in symptoms:
            if s.get("duration_days") is None:
                missing.append(f"duration for {s.get('name', 'unknown symptom')}")

    total_checks = len(REQUIRED_CASE_FIELDS) + 1
    score = (total_checks - len(missing)) / total_checks
    return max(score, 0.0), missing