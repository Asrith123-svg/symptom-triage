\# Symptom Triage API



An API that accepts patient symptom cases, stores them in MySQL, and (in later milestones) checks for red-flag symptoms and missing information before any AI triage. Output is for prototype and learning only, not medical advice.



\## Problem



AI symptom tools often give confident answers even when the information is incomplete or the symptoms are dangerous. This service is designed to recognize when a case is too incomplete to assess, escalate red flags immediately, and route unclear cases to a clinician instead of guessing.



\## Current status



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

