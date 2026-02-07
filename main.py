from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.testing import db, skip
import models, schemas, crud
from database import SessionLocal, engine, get_db
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt

app = FastAPI(title = 'Book Api')

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
models.Base.metadata.create_all(bind=engine)

def get_current_user(
        token: str = Depends(oauth2_scheme),
        db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(token, crud.SECRET_KEY, algorithms=[crud.ALGORITHM])
        user_id = payload.get('sub')
    except JWTError:
        raise HTTPException(status_code=401, detail= 'Invalid token')

    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail= 'User not found')

    return user

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post('/books', response_model=schemas.BookResponseMessage)
def create_book(book: schemas.BookCreate, db: Session = Depends(get_db)):
    book = crud.create_book(db, book)
    data = {
        'msg': 'Kitob qoshildi',
        'book': book,
        'status': 201
    }
    return data
@app.get("/books/{book_id}", response_model=schemas.BookResponse)
def read_book(book_id: int, db: Session = Depends(get_db)):
    book = crud.get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.get('/books-pagination', response_model=list[schemas.BookResponse])
def read_books(
        page: int = 1,
        limit: int = 10,
        db: Session = Depends(get_db)):
        skip = (page - 1) * limit
        return crud.get_books_pagination(db, skip = skip, limit = limit)

@app.get('/books/search', response_model=list[schemas.BookResponse])
def search_books(
        q: str,
        db: Session = Depends(get_db)):
        return crud.search_books(db, q)


@app.put("/books/{book_id}", response_model=schemas.BookResponseMessage)
def update_book(
    book_id: int,
    book: schemas.BookUpdate,
    db: Session = Depends(get_db)
):
    updated_book = crud.update_book(db, book_id, book)
    if not updated_book:
        raise HTTPException(status_code=404, detail="Book not found")

    return {
        "msg": "Kitob to‘liq yangilandi",
        "book": updated_book,
        "status": 200
    }


@app.patch("/books/{book_id}", response_model=schemas.BookResponseMessage)
def partial_update_book(
    book_id: int,
    book: schemas.BookUpdate,
    db: Session = Depends(get_db)
):
    updated_book = crud.update_book(db, book_id, book)
    if not updated_book:
        raise HTTPException(status_code=404, detail="Book not found")

    return {
        "msg": "Kitob qisman yangilandi",
        "book": updated_book,
        "status": 200
    }

@app.delete("/books/{book_id}", response_model=schemas.BookResponseMessage)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    deleted_book = crud.delete_book(db, book_id)
    if not deleted_book:
        raise HTTPException(status_code=404, detail="Book not found")

    return {
        "msg": "Kitob o‘chirildi",
        "book": deleted_book,
        "status": 200
    }