from fastapi import APIRouter, Depends

from db.models import UserRecord
from utils.auth import get_current_user

router = APIRouter(tags=["core"])


@router.get("/")
def root(user: UserRecord = Depends(get_current_user)):
    return {"message": "ChatBox API is running ok.", "version": "0.1.0"}


@router.get("/healthz")
def healthz():
    return {"status": "ok"}
