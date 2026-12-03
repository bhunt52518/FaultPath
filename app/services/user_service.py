from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository




class UserService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = UserRepository(db)

    def create_user(self, username: str, display_name: str, role: UserRole = UserRole.TECHNICIAN) -> User:
        retrieved_user = self.repository.get_by_username(username)

        if retrieved_user is not None:
            raise ValueError("Username already exists.")

        new_user = User(username=username, display_name=display_name, role=role)

        try:
            created_user = self.repository.create_user(new_user)
            self.db.commit()

        except IntegrityError as error:
            self.db.rollback()
            raise ValueError("Username already exists.") from error

        except Exception:
            self.db.rollback()
            raise

        return created_user