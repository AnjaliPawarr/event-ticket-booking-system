from datetime import date, datetime, time, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.event_schemas import AddSeatsRequest, EventCreate, EventResponse
from app.models import Booking, Event

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_event(data: EventCreate, db: Session = Depends(get_db)):
    event = Event(**data.model_dump())
    db.add(event)
    save_event(db)
    return event


def save_event(db: Session) -> None:
    """Commit, turning a duplicate event code into a clear error."""
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Event code already exists")


def find_event(event_id: int, db: Session = Depends(get_db)) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Event not found")
    return event


def upcoming_events(db: Session):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    return db.query(Event).filter(Event.starts_at > now).order_by(Event.starts_at)


@router.get("", response_model=list[EventResponse], dependencies=[Depends(get_current_user)])
def list_events(db: Session = Depends(get_db)):
    return upcoming_events(db).all()


@router.get(
    "/search", response_model=list[EventResponse], dependencies=[Depends(get_current_user)]
)
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
    db: Session = Depends(get_db),
):
    """Search upcoming events. Every filter is optional; dates are inclusive UTC days."""
    query = upcoming_events(db)
    if name:
        query = query.filter(Event.name.icontains(name, autoescape=True))
    if venue:
        query = query.filter(Event.venue.icontains(venue, autoescape=True))
    if category:
        query = query.filter(func.lower(Event.category) == category.lower())
    if date_from:
        query = query.filter(Event.starts_at >= datetime.combine(date_from, time.min))
    if date_to:
        next_day = date_to + timedelta(days=1)
        query = query.filter(Event.starts_at < datetime.combine(next_day, time.min))
    if min_price is not None:
        query = query.filter(Event.price >= min_price)
    if max_price is not None:
        query = query.filter(Event.price <= max_price)
    return query.all()


@router.put("/{event_id}", response_model=EventResponse, dependencies=[Depends(require_admin)])
def update_event(
    data: EventCreate, event: Event = Depends(find_event), db: Session = Depends(get_db)
):
    for field, value in data.model_dump().items():
        setattr(event, field, value)
    save_event(db)
    return event


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_event(event: Event = Depends(find_event), db: Session = Depends(get_db)):
    if db.query(Booking).filter(Booking.event_id == event.id).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Event has bookings and cannot be deleted")
    db.delete(event)
    db.commit()


@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse,
    dependencies=[Depends(require_admin)],
)
def add_seats(
    data: AddSeatsRequest, event: Event = Depends(find_event), db: Session = Depends(get_db)
):
    # The database does the addition, so parallel requests cannot overwrite each other
    event.seats_available = Event.seats_available + data.seats
    db.commit()
    return event
