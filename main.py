from typing import Optional

import uvicorn
from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from db.database import get_db
from db.models import UserRecord

# create our main object
app = FastAPI()


# decorator: if someone wants to access the default route do this
@app.get("/")
def read_root(db: Session = Depends(get_db)):
    # what will happen when we run
    users = db.query(UserRecord).all()
    return users


# post
@app.post("/users/")
def create_user(
    email: str,
    name: Optional[str] = None,
    phone: Optional[str] = None,
    avatar_url: Optional[str] = None,
    password_hash: Optional[str] = None,
    github_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    new_user = UserRecord(
        email=email,
        name=name,
        phone=phone,
        avatar_url=avatar_url,
        password_hash=password_hash,
        github_id=github_id,
    )

    db.add(new_user)
    db.commit()
    return new_user


# put
@app.put("/update")
def update_user(
    user_id: int,
    email: Optional[str] = None,
    name: Optional[str] = None,
    phone: Optional[str] = None,
    avatar_url: Optional[str] = None,
    password_hash: Optional[str] = None,
    github_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    user = db.query(UserRecord).filter(UserRecord.id == user_id).first()

    if not user:
        return "Error: user not found"

    if email is not None:
        user.email = email
    if name is not None:
        user.name = name
    if phone is not None:
        user.phone = phone
    if avatar_url is not None:
        user.avatar_url = avatar_url
    if password_hash is not None:
        user.password_hash = password_hash
    if github_id is not None:
        user.github_id = github_id

    db.commit()
    return user


# delete
@app.delete("/delete")
def delete_user(user_id: int, db: Session = Depends(get_db)):

    user = db.query(UserRecord).filter(UserRecord.id == user_id).first()

    if user:
        db.delete(user)
        db.commit()
        return {f"the user with ID {user_id} was deleted succesfully"}
    else:
        return {f"Error: No user was found with the {user_id}."}


def main():
    # start our app serve 0000 and port 8000
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()
