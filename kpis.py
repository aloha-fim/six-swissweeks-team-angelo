from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from .. import crud
from ..database import get_session

router = APIRouter(tags=["kpis"])


@router.get("/kpis")
async def get_kpis(db: AsyncSession = Depends(get_session)):
    """`kpis` -- the "Book at a glance" cards.

    clients + aum are derived from the book; netNewMoney + profitability come
    from the single-row book_metrics table.
    """
    return await crud.get_kpis(db)
