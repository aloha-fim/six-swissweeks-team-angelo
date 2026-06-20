from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from .. import crud
from ..database import get_session
from ..serializers import serialize_event

router = APIRouter(tags=["events"])


@router.get("/events")
async def list_events(db: AsyncSession = Depends(get_session)):
    """marketEvents -- dashboard event rows + copilot live-alerts rail."""
    return [serialize_event(e) for e in await crud.list_events(db)]


# NOTE: declared before /events/{event_id} so "by-ticker" is not swallowed as an id.
@router.get("/events/by-ticker")
async def event_by_ticker(
    ticker: str = Query(...), db: AsyncSession = Depends(get_session)
):
    """findEventByTicker(ticker). Returns null (200) when there is none."""
    e = await crud.find_event_by_ticker(db, ticker)
    return serialize_event(e) if e else None


@router.get("/events/{event_id}")
async def get_event(event_id: str, db: AsyncSession = Depends(get_session)):
    """getEvent(id). 404 -> notFound() on the route loader."""
    e = await crud.get_event(db, event_id)
    if not e:
        raise HTTPException(status_code=404, detail="Event not found")
    return serialize_event(e)
