from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.career_profile import candidate_dict, get_or_create_candidate

router = APIRouter(prefix="/api/candidate", tags=["candidate"])


@router.get("")
def get_candidate(db: Session = Depends(get_db)):
    candidate = get_or_create_candidate(db)
    return candidate_dict(candidate)
