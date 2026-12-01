from fastapi import FastAPI

from app.routers import board, cleaners

# creates all database tables 
from app.database import create_db_and_tables

# import the models so SQLModel knows which tables exist
import app.models  

app = FastAPI()
app.include_router(board.router)
app.include_router(cleaners.router)

# runs once when the server starts
@app.on_event("startup")
def on_startup():
    create_db_and_tables()


@app.get("/")
def home():
    return {"message": "CleanFlow API is running"}