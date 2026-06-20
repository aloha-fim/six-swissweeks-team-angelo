from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from .. import crud
from ..database import get_session
from ..serializers import serialize_client, serialize_recommendation

router = APIRouter(tags=["clients"])


@router.get("/clients")
async def list_clients(db: AsyncSession = Depends(get_session)):
    """Powers clients.tsx (`clients`) and the copilot client count."""
    return [serialize_client(c) for c in await crud.list_clients(db)]


@router.get("/clients/{client_id}")
async def get_client(client_id: str, db: AsyncSession = Depends(get_session)):
    """getClient(id)."""
    c = await crud.get_client(db, client_id)
    if not c:
        raise HTTPException(status_code=404, detail="Client not found")
    return serialize_client(c)


@router.get("/clients/{client_id}/recommendations")
async def get_client_recommendations(
    client_id: str, db: AsyncSession = Depends(get_session)
):
    """getRecsForClient(clientId) -- drives the recommendation carousel."""
    if not await crud.get_client(db, client_id):
        raise HTTPException(status_code=404, detail="Client not found")
    return [serialize_recommendation(r) for r in await crud.get_recs_for_client(db, client_id)]
