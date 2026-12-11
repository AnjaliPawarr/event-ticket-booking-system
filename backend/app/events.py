from datetime import date, datetime, time, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.event_schemas import EventCreate, EventResponse
from app.models import Event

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
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Event code already exists")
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
