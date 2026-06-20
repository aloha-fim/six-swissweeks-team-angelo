from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from .. import crud
from ..database import get_session
from ..serializers import serialize_recommendation

router = APIRouter(tags=["recommendations"])


@router.get("/recommendations")
async def list_recommendations(db: AsyncSession = Depends(get_session)):
    """All open recommendations -- the dashboard "Next best actions" list."""
    return [serialize_recommendation(r) for r in await crud.list_recommendations(db)]


@router.get("/recommendations/by-ticker")
async def recommendation_by_ticker(
    clientId: str = Query(...),
    ticker: str = Query(...),
    db: AsyncSession = Depends(get_session),
):
    """findRecByTicker(clientId, ticker). Returns null (200) when there is none,
    matching the frontend's `findRecByTicker(...) ?? null` usage for alert links."""
    r = await crud.find_rec_by_ticker(db, clientId, ticker)
    return serialize_recommendation(r) if r else None


@router.get("/recommendations/{rec_id}")
async def get_recommendation(rec_id: str, db: AsyncSession = Depends(get_session)):
    """getRecommendation(id). 404 -> notFound() on the route loader."""
    r = await crud.get_recommendation(db, rec_id)
    if not r:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    return serialize_recommendation(r)
