from typing import Annotated

from datetime import datetime
from sqlmodel import Field, SQLModel

class Cleaner(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    area: str
    allergy: str = ""   
    is_sick: bool = False


class Customer(SQLModel, table = True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    pets: str = ""
    area: str
    address: str
    key_location: str 

class Visit(SQLModel, table = True):
    id: int | None = Field(default=None, primary_key=True)
    start: datetime
    end: datetime
    customer_id: int = Field(foreign_key="customer.id")
    cleaner_id: int | None = Field(default=None, foreign_key="cleaner.id")
    status: str = "assigned" 

class Message(SQLModel, table = True):
    id: int | None = Field(default=None, primary_key=True)
    text: str 
    recipient: str
    created_at: datetime = Field(default_factory=datetime.now)
    channel: str  

    

    



