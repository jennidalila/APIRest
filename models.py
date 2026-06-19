from sqlmodel import Field, SQLModel


class Hero(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    age: int | None = Field(default=None, index=True)
    secret_name: str


class User(SQLModel, table=True):
    ci: str | None = Field(default=None, primary_key=True)
    username: str = Field(index=True)
    full_name: str 
    password_hash: str