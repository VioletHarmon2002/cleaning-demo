from fastapi.testclient import TestClient
from app.main import app
from app.seed import create_demo_db

client = TestClient(app)

def test_allergic_cleaner_is_not_candidate():
    create_demo_db()
    response = client.get("/api/visits/1/candidates")
    candidates = response.json()
    names = []
    for c in candidates:
        names.append(c["name"])
    assert "Olli Mäkinen" not in names #    # Olli is allergic to cats, Lahtinen has a cat, if olli in names test fails 

def test_busy_cleaner_is_not_candidate():
    create_demo_db()
    response = client.get("/api/visits/1/candidates")
    names = [c["name"] for c in response.json()]
    assert "Leila Hassan" not in names


def test_best_candidate_knows_customer():
    create_demo_db()
    response = client.get("/api/visits/1/candidates")
    best = response.json()[0]
    assert best["name"] == "Sanna Nyström"
    assert "knows customer" in best["reasons"]
