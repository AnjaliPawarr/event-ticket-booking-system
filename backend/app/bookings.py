from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_validator
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Booking, Event, User

router = APIRouter(prefix="/api", tags=["bookings"])


class BookingRequest(BaseModel):
    tickets: StrictInt = Field(gt=0, le=1_000_000)


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    tickets: int
    total_price: int
    booked_at: datetime
    status: str

    @field_validator("booked_at")
    @classmethod
    def mark_utc(cls, value: datetime) -> datetime:
        return value.replace(tzinfo=timezone.utc)


@router.post(
    "/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_tickets(
    event_id: int,
    data: BookingRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    # Check and decrease seats in one statement, so two requests cannot both win
    price = db.execute(
        update(Event)
        .where(
            Event.id == event_id,
            Event.starts_at > now,
            Event.seats_available >= data.tickets,
        )
        .values(seats_available=Event.seats_available - data.tickets)
        .returning(Event.price)
    ).scalar_one_or_none()

    if price is None:
        raise booking_error(db.get(Event, event_id), now)

    booking = Booking(
        user_id=user.id,
        event_id=event_id,
        tickets=data.tickets,
        total_price=price * data.tickets,
        booked_at=now,
    )
    db.add(booking)
    db.commit()  # seats and booking are saved together
    return booking


def booking_error(event: Event | None, now: datetime) -> HTTPException:
    """Explain why no seats were reserved."""
    if event is None:
        return HTTPException(status.HTTP_404_NOT_FOUND, "Event not found")
    if event.starts_at <= now:
        return HTTPException(status.HTTP_400_BAD_REQUEST, "Event has already started")
    return HTTPException(status.HTTP_409_CONFLICT, "Not enough seats available")


@router.get("/bookings/me", response_model=list[BookingResponse])
def my_bookings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Booking).filter(Booking.user_id == user.id).order_by(Booking.id.desc()).all()
