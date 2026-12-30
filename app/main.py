from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, SessionLocal, engine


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
    case = models.Case(
        age=payload.age,
        sex=payload.sex,
        complaint=payload.complaint,
        status="open",
    )
    case.symptoms = [models.Symptom(**s.model_dump()) for s in payload.symptoms]

    db.add(case)
    db.commit()
    db.refresh(case)
    return {"id": case.id, "status": case.status}