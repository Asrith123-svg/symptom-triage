\# Symptom Triage API



An API that accepts patient symptom cases, stores them in MySQL, and (in later milestones) checks for red-flag symptoms and missing information before any AI triage. Output is for prototype and learning only, not medical advice.



\## Problem



AI symptom tools often give confident answers even when the information is incomplete or the symptoms are dangerous. This service is designed to recognize when a case is too incomplete to assess, escalate red flags immediately, and route unclear cases to a clinician instead of guessing.



\## Current status

\- Follow-up endpoint (`GET /cases/{id}/followup`) asks one question per gap using an LLM client interface. Currently uses a fake client; invalid model output routes the case to clinician review.
- Clinician review: `GET /reviews` lists cases awaiting review. `POST /reviews/{id}` records the decision and writes an audit log row in the same transaction.


\- Red-flag rules (chest pain, stroke signs, severe bleeding) escalate cases immediately, with no AI involved.

\- Completeness check returns a score and the missing items.

\- Each case gets a triage status: `escalated\_urgent`, `needs\_followup`, or `ready\_for\_triage`.

\- Unit tests run with `docker compose run --rm api python -m pytest -v`.

\- Known limitation: red-flag matching uses exact phrases, so variations like "chest pressure" won't trigger the rule yet.



\- `POST /cases`: validates a case with Pydantic and stores it with its symptoms in MySQL, in one transaction.

\- Runs locally with Docker Compose (API + MariaDB).



\## Run it



```bash

docker compose up --build

```



Then open http://localhost:8000/docs.



\## Planned



\- Red-flag and completeness rules, with unit tests

\- LLM follow-up questions and triage suggestions, with JSON validation

\- Clinician review queue and audit log

\- Evaluation on synthetic cases, run in CI

