from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.database import get_session
from app.models import Cleaner, Customer, Visit

router = APIRouter(prefix="/api")
HELSINKI = ZoneInfo("Europe/Helsinki")


@router.post("/cleaners/{cleaner_id}/sick")
def mark_sick(cleaner_id: int, session: Session = Depends(get_session)):
    cleaner = session.get(Cleaner, cleaner_id)
    cleaner.is_sick = True
    session.add(cleaner)       # mark the changed object to be saved

    cleaner_visit = session.exec(select(Visit).where(Visit.cleaner_id==cleaner_id)).all()
    for visit in cleaner_visit:
        if visit.status == "assigned":
            visit.cleaner_id = None
            visit.status = "uncovered"
            session.add(visit)

    session.commit()           # save changes to the database
    session.refresh(cleaner)   # reload fresh data from the database
    return cleaner








    





