from sqlalchemy import Column, Integer, String, Text, Numeric
from database import Base

class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    author = Column(String, nullable=False)
    desc = Column(Text)
    price = Column(Numeric)
    color = Column(String)
