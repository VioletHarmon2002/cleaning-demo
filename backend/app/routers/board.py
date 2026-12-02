from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.database import get_session
from app.models import Cleaner, Customer, Visit, Message
from app.seed import create_demo_db 

router = APIRouter(prefix="/api")
HELSINKI = ZoneInfo("Europe/Helsinki")

@router.post("/demo/reset")
def reset_demo():
    create_demo_db()
    return {"status": "ok"}

@router.get("/board")
def get_board(session: Session = Depends(get_session)):
    cleaners = session.exec(select(Cleaner)).all()
    all_visits = session.exec(select(Visit)).all()

    #  keep only today's visits -
    today = datetime.now(HELSINKI).date()
    today_visits = []

    for visit in all_visits:
        visit_day = visit.start.astimezone(HELSINKI).date()
        if visit_day == today:
            today_visits.append(visit)

    # add customer info to each visit 
    visits_for_board = []                                 

    for visit in today_visits:                            
        # Find the customer by id (visit has only customer_id)
        customer = session.get(Customer, visit.customer_id) #1st parameter = which table, 2nd = id of the row to find
        visits_for_board.append({                         
            "id": visit.id,
            "start": visit.start,
            "end": visit.end,
            "status": visit.status,
            "cleaner_id": visit.cleaner_id,
            "customer_name": customer.name,
            "area": customer.area,
            "pets": customer.pets,
            "key_location": customer.key_location,
        })
    return {"cleaners": cleaners, "visits": visits_for_board}   # CHANGED



@router.get("/outbox")
def get_outbox(session: Session = Depends(get_session)):
    messages = session.exec(select(Message)).all()
    return messages