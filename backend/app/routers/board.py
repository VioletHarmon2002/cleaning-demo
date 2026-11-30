from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.database import get_session
from app.models import Cleaner, Customer, Visit

router = APIRouter(prefix="/api")
HELSINKI = ZoneInfo("Europe/Helsinki")


