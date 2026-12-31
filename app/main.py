from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, SessionLocal, engine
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