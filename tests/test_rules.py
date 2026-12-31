from app.rules import check_completeness, find_red_flags


def test_chest_pain_is_flagged():
    assert find_red_flags(["Chest Pain"]) == ["possible cardiac event"]


def test_headache_is_not_flagged():
    assert find_red_flags(["headache"]) == []


def test_complete_case_scores_full():
    case = {
        "age": 45,
        "sex": "female",
        "complaint": "headache",
        "symptoms": [{"name": "headache", "duration_days": 2}],
    }
    score, missing = check_completeness(case)
    assert score == 1.0
    assert missing == []


def test_missing_symptoms_is_incomplete():
    case = {"age": 45, "sex": "female", "complaint": "headache", "symptoms": []}
    score, missing = check_completeness(case)
    assert score < 1.0
    assert "symptoms" in missing


def test_missing_duration_is_incomplete():
    case = {
        "age": 45,
        "sex": "female",
        "complaint": "headache",
        "symptoms": [{"name": "headache", "duration_days": None}],
    }
    score, missing = check_completeness(case)
    assert score < 1.0
    assert "duration for headache" in missing