from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models.user import User




class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_user(self, user: User) -> User:
        self.db.add(user)

        return user

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_by_username(self, username: str) -> User | None:
        retrieved_user = select(User).where(User.username == username)

        return self.db.scalars(retrieved_user).first()