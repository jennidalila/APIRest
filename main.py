from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlmodel import select

from auth import create_access_token, get_current_user, hash_password, verify_password
from models import Hero, User
from session import SessionDep, create_db_and_tables


class UserCreate(BaseModel):
    ci: str
    username: str
    full_name: str
    password: str


app=FastAPI()

@app.on_event("startup")
def on_startup():
    create_db_and_tables()
    

@app.get("/")
async def index():
    return("hiii")

@app.post("/heroes/")
def create_hero(hero: Hero, session: SessionDep) -> Hero:
    session.add(hero)
    session.commit()
    session.refresh(hero)
    return hero


@app.get("/heroes/")
def read_heroes(session: SessionDep, offset: int = 0, limit: Annotated[int, Query(le=100)] = 100,) -> list[Hero]:
    heroes = session.exec(select(Hero).offset(offset).limit(limit)).all()
    return heroes


@app.get("/heroes/{hero_id}")
def read_hero(hero_id: int, session: SessionDep) -> Hero:
    hero = session.get(Hero, hero_id)
    if not hero:
        raise HTTPException(status_code=404, detail="Hero not found")
    return hero


@app.delete("/heroes/{hero_id}")
def delete_hero(hero_id: int, session: SessionDep, current_user: User = Depends(get_current_user)):
    hero = session.get(Hero, hero_id)
    if not hero:
        raise HTTPException(status_code=404, detail="Hero not found")
    session.delete(hero)
    session.commit()
    return {"ok": True}

#----------------------------------------------------------------------

@app.post("/users/")
def create_user(user_data: UserCreate, session: SessionDep) -> User:
    user = User(
        ci=user_data.ci,
        username=user_data.username,
        full_name=user_data.full_name,
        password_hash=hash_password(user_data.password)
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

@app.get("/users/")
def get_users(session: SessionDep, limit: Annotated[int, Query(le=100)] = 100) -> list[User]:
    users = session.exec(select(User).limit(limit)).all()
    return users

@app.get("/users/{ci}")
def get_user_by_ci(ci: str, session: SessionDep) -> User:
    user = session.get(User, ci)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.delete("/users/{ci}")
def delete_user(ci: str, session: SessionDep):
    user = session.get(User, ci)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    session.delete(user)
    session.commit()
    return {"ok": True}

#----------------------------------------------------------------------

@app.post("/login")
def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], session: SessionDep):
    user = session.exec(select(User).where(User.username == form_data.username)).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect username or password")

    access_token = create_access_token({"sub": user.ci})
    return {"access_token": access_token, "token_type": "bearer"}
        