import os
import logging
from fastapi import FastAPI, HTTPException, Depends, Security
from fastapi.security.api_key import APIKeyHeader
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, field_validator, constr
from sqlalchemy import create_engine, Column, Integer, String, text
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# 1. 스택 트레이스 노출 방지 — 내부 로깅만 수행
logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)

app = FastAPI()

DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///./users.db')
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. ORM 사용 — SQL Injection 방지
class UserModel(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)

Base.metadata.create_all(bind=engine)

# 3. API Key 인증
API_KEY = os.environ.get('API_KEY', 'change-me-in-production')
api_key_header = APIKeyHeader(name='X-API-Key', auto_error=False)

def verify_api_key(key: str = Security(api_key_header)):
    if key != API_KEY:
        raise HTTPException(status_code=403, detail='Invalid or missing API Key')
    return key

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 1. 입력값 형식 및 길이 검증 — Pydantic 모델
class UserCreate(BaseModel):
    name: constr(min_length=1, max_length=100, strip_whitespace=True)
    email: EmailStr

    @field_validator('name')
    @classmethod
    def name_must_be_alpha(cls, v):
        if not all(c.isalpha() or c.isspace() for c in v):
            raise ValueError('Name must contain only letters and spaces')
        return v

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    class Config:
        from_attributes = True

# 4. 전역 예외 핸들러 — 내부 오류 정보 미노출
@app.exception_handler(Exception)
async def generic_exception_handler(request, exc):
    logger.error("Unhandled exception: %s", exc, exc_info=True)
    return JSONResponse(status_code=500, content={'error': 'Internal server error'})

@app.post('/users', response_model=UserResponse, status_code=201)
def create_user(
    user: UserCreate,
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key)
):
    try:
        existing = db.query(UserModel).filter(UserModel.email == user.email).first()
        if existing:
            raise HTTPException(status_code=409, detail='Email already registered')
        db_user = UserModel(name=user.name, email=user.email)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("DB error: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail='Internal server error')