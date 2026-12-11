"""Create or promote an admin: python -m app.create_admin you@example.com"""
import sys
from getpass import getpass

from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine
from app.models import User
from app.schemas import RegisterRequest
from app.security import hash_password


def create_admin(db: Session, email: str, password: str) -> None:
    data = RegisterRequest(email=email, password=password)  # same rules as registration
    user = db.query(User).filter(User.email == data.email).first() or User(email=data.email)
    # Reset the password too, in case someone else registered this email first
    user.password_hash = hash_password(data.password)
    user.role = "admin"
    db.add(user)
    db.commit()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m app.create_admin <email>")
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        # getpass keeps the password out of the screen and shell history
        create_admin(session, sys.argv[1], getpass("Admin password (8+ characters): "))
    print("Admin is ready")
