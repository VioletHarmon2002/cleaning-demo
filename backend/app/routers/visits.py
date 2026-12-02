from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.database import get_session
from app.models import Cleaner, Customer, Visit, Message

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

#this gives us candidates for exact visit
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


#assign the best candidate for the visit, so visit is his now
@router.post("/visits/{visit_id}/assign/{cleaner_id}")
def assign_candidates(visit_id: int, cleaner_id: int, session: Session = Depends(get_session)):
    visit = session.get(Visit, visit_id)  # the visit without a cleaner
    cleaner = session.get(Cleaner, cleaner_id)  # the cleaner the supervisor chose
    customer = session.get(Customer, visit.customer_id)  # the customer of this visit

    # give the visit to the new cleaner
    visit.cleaner_id = cleaner.id
    visit.status = "assigned"
    session.add(visit)

    # visit time as text, in Helsinki time polished
    start = visit.start.astimezone(HELSINKI).strftime("%H:%M")
    end = visit.end.astimezone(HELSINKI).strftime("%H:%M")

    # message to the cleaner saved in outbox
    msg_cleaner = Message(
        text=f"New visit today {start}–{end}: {customer.name}, {customer.address}. Key: {customer.key_location}",
        recipient=cleaner.name,
        channel="sms",
    )
    session.add(msg_cleaner)

    # message to the customer
    msg_customer = Message(
        text=f"Hi! Your regular cleaner is sick today. {cleaner.name} will come instead, {start}–{end}. – Cover Board",
        recipient=customer.name,
        channel="email",
    )
    session.add(msg_customer)

    # save everything together
    session.commit()
    session.refresh(visit)
    return visit



