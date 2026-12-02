from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo  
from sqlmodel import Session, SQLModel

from app.database import engine
from app.models import Cleaner, Customer, Visit, Message

HELSINKI = ZoneInfo("Europe/Helsinki")
def at(day: date, hour: int) -> datetime:
    return datetime.combine(day, time(hour, 0), tzinfo=HELSINKI)

def create_demo_db():
    # start from a clean database every time
    SQLModel.metadata.drop_all(engine)    # delete all tables (with data)
    SQLModel.metadata.create_all(engine)  # create empty tables again

    
    aino = Cleaner(name="Aino Virtanen", area="Kallio")
    sanna = Cleaner(name="Sanna Nyström", area="Lauttasaari")
    olli = Cleaner(name="Olli Mäkinen", area="Lauttasaari", allergy="cat")
    leila = Cleaner(name="Leila Hassan", area="Kallio")
    mikko = Cleaner(name="Mikko Laine", area="Kallio", allergy="dog")
    emma = Cleaner(name="Emma Koski", area="Espoo")
    juha = Cleaner(name="Juha Korpela", area="Espoo", is_sick=True)

   
    lahtinen = Customer(name="Lahtinen", area="Lauttasaari", pets="cat",address="Isokaari 12", key_location="Key box at the door")
    korhonen = Customer(name="Korhonen", area="Kallio", address="Fleminginkatu 5", key_location="Customer at home")
    nieminen = Customer(name="Nieminen", area="Espoo", pets="dog", address="Tapiontori 3", key_location="Office key cabinet")
    makela = Customer(name="Mäkelä", area="Kallio", address="Helsinginkatu 20", key_location="Key box at the door")
    laine = Customer(name="Laine", area="Lauttasaari", address="Otavantie 7", key_location="Customer at home")
    salo = Customer(name="Salo", area="Kallio",address="Vaasankatu 9", key_location="Office key cabinet")
    heikkinen = Customer(name="Heikkinen", area="Espoo", address="Leppävaarankatu 4", key_location="Key box at the door")
    koskinen = Customer(name="Koskinen", area="Lauttasaari", address="Pohjoiskaari 15", key_location="Customer at home")

    with Session(engine) as session:
        # 1st commit: save cleaners and customers so now they have ids
        session.add_all([aino, sanna, olli, leila, mikko, emma, juha, lahtinen, korhonen, nieminen, makela, laine, salo, heikkinen, koskinen])
        session.commit()

        
        today = datetime.now(HELSINKI).date()
        last_week = today - timedelta(days=7)

        visits = [
            # for today: Aino (will get sick in the demo)
            Visit(start=at(today, 9), end=at(today, 12), customer_id=lahtinen.id, cleaner_id=aino.id),
            Visit(start=at(today, 13), end=at(today, 15), customer_id=korhonen.id, cleaner_id=aino.id),
            Visit(start=at(today, 16), end=at(today, 18), customer_id=nieminen.id, cleaner_id=aino.id),
            # for today: other cleaners
            Visit(start=at(today, 8), end=at(today, 11), customer_id=makela.id, cleaner_id=leila.id),
            Visit(start=at(today, 16), end=at(today, 18), customer_id=salo.id, cleaner_id=leila.id),
            Visit(start=at(today, 14), end=at(today, 17), customer_id=laine.id, cleaner_id=sanna.id),
            Visit(start=at(today, 15), end=at(today, 18), customer_id=koskinen.id, cleaner_id=olli.id),
            Visit(start=at(today, 15), end=at(today, 18), customer_id=heikkinen.id, cleaner_id=emma.id),
            # last week (done) , cleaner "knows the customer", so suitable
            Visit(start=at(last_week, 9), end=at(last_week, 12), customer_id=lahtinen.id, cleaner_id=sanna.id, status="done"),
            Visit(start=at(last_week, 13), end=at(last_week, 15), customer_id=korhonen.id, cleaner_id=leila.id, status="done"),
        ]

        # 2nd commit: save visits
        session.add_all(visits)
        session.commit()

    print("Demo data created")


# runs only when started with: python -m app.seed
if __name__ == "__main__":
    create_demo_db()
