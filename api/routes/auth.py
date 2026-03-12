from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from db.database import get_db
from db.models import UserRecord
from models.auth import SignUpRequest, TokenResponse, UserResponse
from utils.auth import create_token, hash_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
def login():
    pass


@router.post(
    "/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED
)
def signup(body: SignUpRequest, db: Session = Depends(get_db)):
    if db.query(UserRecord).filter(UserRecord.email == body.email).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User account with this email already exists",
        )

    user = UserRecord(
        email=body.email,
        name=body.name,
        password_hash=hash_password(body.password),
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User account with this email already exists",
        )

    return TokenResponse(
        access_token=create_token(user.id), user=UserResponse.model_validate(user)
    )
