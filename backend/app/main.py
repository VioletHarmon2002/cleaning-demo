from fastapi import FastAPI
from pathlib import Path
from app.routers import board, cleaners, visits

# fills the database with fresh demo data
from app.seed import create_demo_db

# import the models so SQLModel knows which tables exist
import app.models  


app = FastAPI()
app.include_router(board.router)
app.include_router(cleaners.router)
app.include_router(visits.router)

# Serve the frontend folder (index.html, css, js) on http://localhost:8000
FRONTEND_DIR = Path(__file__).parent.parent.parent / "frontend"
app.frontend("/", directory=FRONTEND_DIR)

# runs once when the server starts (on Render also after it wakes up),
# so the demo always has visits for today
@app.on_event("startup")
def on_startup():
    create_demo_db()


