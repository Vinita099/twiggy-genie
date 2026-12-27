
import uuid
import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import User
from app.schemas.user import (
    UserSignup,
    UserLogin,
    UserResponse,
    EvalProfile,
    TokenResponse
)
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)
from app.core.dependencies import get_current_user


router = APIRouter(prefix="/api", tags=["Authentication"])


@router.post("/auth/signup", response_model=TokenResponse,
             status_code=201)
def signup(data: UserSignup, db: Session = Depends(get_db)):

    email = data.email.lower()

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    user = User(
        name=data.name,
        email=email,
        password_hash=hash_password(data.password),
        city=data.city,
        address=data.address,
        lat=data.lat,
        lng=data.lng,
        diet=data.diet,
        allergens=data.allergens,
        budget=data.budget
    )

    db.add(user)

    try:
        db.flush()
        user_id = user.id
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Unable to create account"
        )

    return {"token": create_access_token(user_id)}


@router.post("/auth/login", response_model=TokenResponse)
def login(data: UserLogin, db: Session = Depends(get_db)):

    user = db.query(User).filter(
        User.email == data.email.lower()
    ).first()

    if not user or not verify_password(
        data.password, user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return {"token": create_access_token(user.id)}


@router.get("/auth/me", response_model=UserResponse)
def get_profile(
    user: User = Depends(get_current_user)
):
    return user


@router.post("/eval/token", response_model=TokenResponse)
def create_eval_token(
    data: EvalProfile,
    db: Session = Depends(get_db)
):
    unique_id = uuid.uuid4().hex

    user = User(
        name="Evaluation User",
        email=f"eval_{unique_id}@example.com",
        password_hash=hash_password(secrets.token_urlsafe(32)),
        city=data.city,
        diet=data.diet,
        allergens=data.allergens,
        budget=data.budget
    )

    db.add(user)
    db.flush()

    user_id = user.id

    db.commit()

    return {"token": create_access_token(user_id)}
