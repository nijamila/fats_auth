from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from . import models, schemas, crud, auth
from .database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/signup", response_model=schemas.UserOut)
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = crud.get_user_by_phone(db, user.phone)
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")
    db_user = crud.create_user(db, user.phone, user.password)
    return db_user

@app.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user_by_phone(db, form_data.username)
    if not user or not crud.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    access_token = auth.create_access_token({"sub": user.phone})
    refresh_token = auth.create_refresh_token({"sub": user.phone})
    return {"access_token": access_token, "token_type": "bearer", "refresh_token": refresh_token}

@app.post("/login/refresh", response_model=schemas.Token)
def refresh(refresh_token: str):
    payload = auth.decode_token(refresh_token)
    if not payload or "sub" not in payload:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    access_token = auth.create_access_token({"sub": payload["sub"]})
    new_refresh = auth.create_refresh_token({"sub": payload["sub"]})
    return {"access_token": access_token, "token_type": "bearer", "refresh_token": new_refresh}

@app.post("/logout")
def logout():
    return {"message": "Logged out"}

@app.post("/reset-password")
def reset_password(data: schemas.ResetPassword, db: Session = Depends(get_db)):
    user = crud.reset_user_password(db, data.phone, data.new_password)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "Password reset successfully"}