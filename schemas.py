from pydantic import BaseModel
from typing import Optional
from decimal import Decimal

class BookCreate(BaseModel):
    title: str
    author: str
    desc: Optional[str] = None
    price: Decimal
    color: Optional[str] = None

class BookResponse(BookCreate):
    id: int

    class Config:
        from_attributes = True

class BookResponseMessage(BaseModel):
    msg: str
    book: BookResponse
    status: int

class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    desc: Optional[str] = None
    price: Optional[Decimal] = None


