from fastapi import FastAPI, Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, EmailStr, Field, field_validator
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
import re

DATABASE_URL = "sqlite:///./users.db"
API_KEY = "super-secret-api-key"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

app = FastAPI(debug=False)

api_key_header = APIKeyHeader(name="X-API-Key")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), nullable=False)
    email = Column(String(255), unique=True, nullable=False)


Base.metadata.create_all(bind=engine)


class UserCreate(BaseModel):
    username: str = Field(
        min_length=2,
        max_length=50
    )
    email: EmailStr = Field(
        max_length=255
    )

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str):
        if not re.fullmatch(r"^[a-zA-Z0-9_가-힣\s]+$", value):
            raise ValueError("Invalid username format")
        return value.strip()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return HTTPException(
        status_code=500,
        detail="Internal server error"
    )


@app.post("/users")
def create_user(
    user: UserCreate,
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key)
):
    try:
        existing_user = db.query(User).filter(
            User.email == user.email
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Email already exists"
            )

        new_user = User(
            username=user.username,
            email=user.email
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {
            "id": new_user.id,
            "username": new_user.username,
            "email": new_user.email
        }

    except HTTPException:
        raise

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database error"
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unexpected server error"
        )