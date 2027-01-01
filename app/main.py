import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, SessionLocal, engine
from .llm import FakeLLM, GeminiClient, build_followup_prompt, parse_followup
from .rules import check_completeness, find_red_flags


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Creates tables on startup. Day 1 shortcut; we'll move to Alembic later.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Symptom Triage API", lifespan=lifespan)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


if os.getenv("LLM_API_KEY"):
    llm_client = GeminiClient()
else:
    llm_client = FakeLLM('{"question": "How long have you had these symptoms?", "topic": "duration"}')


@app.post("/cases", status_code=201)
def create_case(payload: schemas.CaseIn, db: Session = Depends(get_db)):
    symptom_names = [s.name for s in payload.symptoms]
    red_flags = find_red_flags(symptom_names)
    score, missing = check_completeness(payload.model_dump())

    if red_flags:
        triage_status = "escalated_urgent"
    elif score < 1.0:
        triage_status = "needs_followup"
    else:
        triage_status = "ready_for_triage"

    case = models.Case(
        age=payload.age,
        sex=payload.sex,
        complaint=payload.complaint,
        status="open",
        triage_status=triage_status,
    )
    case.symptoms = [models.Symptom(**s.model_dump()) for s in payload.symptoms]

    db.add(case)
    db.commit()
    db.refresh(case)
    return {
        "id": case.id,
        "status": case.status,
        "triage_status": triage_status,
        "red_flags": red_flags,
        "missing": missing,
    }


@app.get("/cases/{case_id}/followup")
def get_followup(case_id: int, db: Session = Depends(get_db)):
    case = db.get(models.Case, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")

    if case.triage_status != "needs_followup":
        return {"case_id": case_id, "followup": None, "reason": "no follow-up needed"}

    symptoms = [{"name": s.name, "duration_days": s.duration_days} for s in case.symptoms]
    _, missing = check_completeness(
        {"age": case.age, "sex": case.sex, "complaint": case.complaint, "symptoms": symptoms}
    )

    
    try:
        raw = llm_client.complete(build_followup_prompt(missing))
    except Exception:
        raw = ""
    followup = parse_followup(raw)

    if followup is None:
        case.triage_status = "needs_review"
        db.commit()
        return {
            "case_id": case_id,
            "followup": None,
            "reason": "A clinician will follow up with this case.",
        }

    return {"case_id": case_id, "followup": followup}

@app.get("/reviews")
def list_reviews(db: Session = Depends(get_db)):
    cases = db.query(models.Case).filter(models.Case.triage_status == "needs_review").all()
    return [
        {"id": c.id, "complaint": c.complaint, "triage_status": c.triage_status}
        for c in cases
    ]


@app.post("/reviews/{case_id}")
def review_case(case_id: int, review: schemas.ReviewIn, db: Session = Depends(get_db)):
    case = db.get(models.Case, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    if case.triage_status != "needs_review":
        raise HTTPException(status_code=409, detail="Case is not awaiting review")

    old_status = case.triage_status
    case.triage_status = review.new_status
    db.add(
        models.AuditLog(
            case_id=case_id,
            old_status=old_status,
            new_status=review.new_status,
            reviewer=review.reviewer,
            reason=review.reason,
        )
    )
    db.commit()
    return {"id": case_id, "triage_status": review.new_status}