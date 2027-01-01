# Symptom Triage API

![CI](https://github.com/Asrith123-svg/symptom-triage/actions/workflows/ci.yml/badge.svg)

An API that accepts patient symptom cases, stores them in MySQL, checks for red-flag symptoms and missing information, and routes unclear cases to a clinician. Output is for prototype and learning only, not medical advice.

## Problem

AI symptom tools often give confident answers even when the information is incomplete or the symptoms are dangerous. This service recognizes when a case is too incomplete to assess, escalates red flags immediately, and routes unclear cases to a clinician instead of guessing.

## Current status

- `POST /cases` validates a case with Pydantic and stores it with its symptoms in MySQL, in one transaction.
- Red-flag rules (chest pain, stroke signs, severe bleeding) escalate cases immediately, with no AI involved.
- Completeness check returns a score and the missing items.
- Each case gets a triage status: `escalated_urgent`, `needs_followup`, or `ready_for_triage`.
- Follow-up endpoint (`GET /cases/{id}/followup`) asks one question per gap through an LLM client interface. Invalid or failed model output routes the case to clinician review.
- Clinician review: `GET /reviews` lists cases awaiting review. `POST /reviews/{id}` records the decision and writes an audit log row in the same transaction.
- Unit tests run with `docker compose run --rm api python -m pytest -v`.
- Evaluation script (`python -m evaluation.run_eval`) reports red-flag miss rate and incomplete-case escalation on synthetic cases.
- GitHub Actions runs the unit tests and the evaluation on every push.
- Runs locally with Docker Compose (API + MariaDB).

## Evaluation

- Original set (17 cases): 17/17 correct after widening the phrase list. This set was used to tune the rules, so it is not a fair test.
- Held-out set (8 cases, written before any rule changes): 3/8 correct. All five red-flag cases with new wording were missed (`crushing pain in my chest`, `numbness on my left side`, `coughing up blood`, `can't speak clearly`, and chest pain with fever). The rules match exact phrases and don't generalize.

## Known limitations

- Red-flag matching uses exact phrases, so variations like "chest pressure" or "coughing up blood" are missed. The held-out result above quantifies this.
- Gemini's free tier is slow and sometimes unavailable, so the follow-up step falls back to clinician review when the model fails.
- Database tables are created at startup, not managed by migrations.
- The evaluation set is small and hand-labeled, so it shows the behavior on these examples, not real-world accuracy.

## Run it

```bash
docker compose up --build
```

Then open http://localhost:8000/docs.
## Run it

...

## AWS

- Image is pushed to a private Amazon ECR repository (`symptom-triage-api`) in us-east-1.
- The Gemini API key is stored in AWS Secrets Manager as `symptom-triage/llm`, not in the image or the repo.
- Deployments use a dedicated IAM user (`triage-app`) with only the permissions it needs.


## Planned

- Validate a broader red-flag phrase list on a new held-out set, not the one used for tuning
- AWS deployment (Secrets Manager, ECR)
- Kubernetes deployment on a local kind cluster