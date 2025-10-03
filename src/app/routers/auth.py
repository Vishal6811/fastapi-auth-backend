from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from src.app.db.database import User, SessionLocal
from src.app.core.security import verify_password, get_current_user,get_password_hash,create_access_token
from datetime import timedelta

router=APIRouter(prefix="/api/v1",tags=["auth"])


class UserCreate(BaseModel):
    username:str
    email:str
    password:str

class UserOut(BaseModel):
    username:str
    email:str

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/register",response_model=UserOut)
async def register(user:UserCreate,db:Session=Depends(get_db)):
    db_user=db.query(User).filter(User.username==user.username).first()
    if db_user:
        raise HTTPException(status_code=400,detail="Username already registered")
    db_email=db.query(User).filter(User.email==user.email).first()
    if db_email:
        raise HTTPException(status_code=400,detail="Email already registered")
    hashed_password=get_password_hash(user.password)
    db_user=User(username=user.username,email=user.email,hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return{"username":db_user.username,"email":db_user.email}

@router.post("/login")
async def login(form_data:OAuth2PasswordRequestForm=Depends(),db:Session=Depends(get_db)):
    user=db.query(User).filter(User.username==form_data.username).first()
    if not user or not verify_password(form_data.password,user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate":"Bearer"},
        )
    access_token=create_access_token(data={"sub":user.username})
    return {"access_token":access_token,"token_type":"bearer"}

@router.get("/me")
async def read_users_me(current_user:str=Depends(get_current_user)):
    return {"username":current_user}