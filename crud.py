from sqlalchemy.orm import Session
from . import models
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_user(db: Session, phone: str, password: str):
    hashed_password = pwd_context.hash(password)
    db_user = models.User(phone=phone, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_phone(db: Session, phone: str):
    return db.query(models.User).filter(models.User.phone == phone).first()

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def reset_user_password(db: Session, phone: str, new_password: str):
    user = get_user_by_phone(db, phone)
    if user:
        user.hashed_password = pwd_context.hash(new_password)
        db.commit()
        db.refresh(user)
    return user
