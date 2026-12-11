from datetime import datetime

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    # unique=True makes the database itself block duplicate accounts
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="user")


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(200))
    venue: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(50))
    starts_at: Mapped[datetime]  # stored as UTC
    price: Mapped[int]  # whole rupees, avoids float rounding
    seats_available: Mapped[int]


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    tickets: Mapped[int]
    total_price: Mapped[int]  # fixed at booking time
    booked_at: Mapped[datetime]  # stored as UTC
    status: Mapped[str] = mapped_column(String(20), default="confirmed")

    event: Mapped["Event"] = relationship()

    @property
    def event_name(self) -> str:
        return self.event.name

    @property
    def event_starts_at(self) -> datetime:
        return self.event.starts_at
