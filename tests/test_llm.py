from app.llm import FakeLLM, build_followup_prompt, parse_followup


def test_valid_followup_is_accepted():
    raw = '{"question": "How long have you had this?", "topic": "duration"}'
    assert parse_followup(raw)["topic"] == "duration"


def test_non_json_is_rejected():
    assert parse_followup("Sure! How long?") is None


def test_unknown_topic_is_rejected():
    raw = '{"question": "Any allergies?", "topic": "allergies"}'
    assert parse_followup(raw) is None


def test_empty_question_is_rejected():
    raw = '{"question": "  ", "topic": "severity"}'
    assert parse_followup(raw) is None


def test_fake_llm_flow_end_to_end():
    client = FakeLLM('{"question": "How severe is it?", "topic": "severity"}')
    prompt = build_followup_prompt(["duration for headache"])
    result = parse_followup(client.complete(prompt))
    assert result["question"] == "How severe is it?"


def test_prompt_lists_missing_items():
    prompt = build_followup_prompt(["symptoms"])
    assert "symptoms" in prompt