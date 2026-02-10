from pydantic import BaseModel

class UserCreate(BaseModel):
    phone: str
    password: str

class UserOut(BaseModel):
    id: int
    phone: str
    is_active: bool

    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    token_type: str
    refresh_token: str

class ResetPassword(BaseModel):
    phone: str
    new_password: str
