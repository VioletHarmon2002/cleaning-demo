from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.database import get_session
from app.models import Cleaner, Customer, Visit

router = APIRouter(prefix="/api")
HELSINKI = ZoneInfo("Europe/Helsinki")


#function for reasons why candiadate suits the best
def get_reasons(cleaner, customer, cleaner_visits):
    reasons = []
    score = 0
    # reason 1: same area
    if cleaner.area == customer.area:
        reasons.append("same area")
        score += 10
    for old_visits in cleaner_visits:
        if old_visits.customer_id ==  customer.id and old_visits.status == "done":
            reasons.append("knows customer") 
            score += 100
    count = 0
    for amount_visits in cleaner_visits:
        if amount_visits.status == "assigned":
            count = count + 1
    reasons.append(f"{count} visits today")
    score -= count   # fewer visits today = better
 

    return reasons, score

@router.get("/visits/{visit_id}/candidates")
def give_candidates(visit_id: int, session: Session = Depends(get_session)):
    visit = session.get(Visit, visit_id) #gives one visit

    customer = session.get(Customer, visit.customer_id) #gives the  ONE customer and info for the visit 
    cleaners  =  session.exec(select(Cleaner)).all()
    candidates = []
    for cleaner in cleaners:
        if cleaner.is_sick == True:
            continue #skip
        if cleaner.allergy and cleaner.allergy == customer.pets:
            continue   # allergic to this pet, skip

        # all visits of this cleaner
        cleaner_visits = session.exec(select(Visit).where(Visit.cleaner_id == cleaner.id)).all()
        busy = False

        # check each of his visits: overlapping
        for other in cleaner_visits:
            if other.start < visit.end and other.end > visit.start:
                busy = True
        if busy:
            continue

        reasons, score = get_reasons(cleaner, customer, cleaner_visits)

        candidates.append({"id": cleaner.id, "name": cleaner.name, "reasons": reasons, "score": score})

    # sort: highest score first
    def by_score(candidate):
        return candidate["score"]
    candidates.sort(key=by_score, reverse=True)

    return candidates    





