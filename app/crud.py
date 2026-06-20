"""
Query helpers, one-to-one with the helper functions the frontend imports from
@/lib/mock-data:

    getClient            -> get_client
    getRecommendation    -> get_recommendation
    getRecsForClient     -> get_recs_for_client
    findRecByTicker      -> find_rec_by_ticker
    getEvent             -> get_event
    findEventByTicker    -> find_event_by_ticker
    clients / recommendations / marketEvents / kpis  -> list_* / get_kpis
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import BookMetric, Client, MarketEvent, Recommendation


# --- Clients --------------------------------------------------------------
async def list_clients(db: AsyncSession) -> list[Client]:
    res = await db.execute(select(Client).order_by(Client.name))
    return list(res.scalars().all())


async def get_client(db: AsyncSession, client_id: str) -> Client | None:
    return await db.get(Client, client_id)


# --- Recommendations ------------------------------------------------------
async def list_recommendations(db: AsyncSession) -> list[Recommendation]:
    res = await db.execute(
        select(Recommendation).order_by(Recommendation.sort_order, Recommendation.id)
    )
    return list(res.scalars().all())


async def get_recommendation(db: AsyncSession, rec_id: str) -> Recommendation | None:
    return await db.get(Recommendation, rec_id)


async def get_recs_for_client(db: AsyncSession, client_id: str) -> list[Recommendation]:
    res = await db.execute(
        select(Recommendation)
        .where(Recommendation.client_id == client_id)
        .order_by(Recommendation.sort_order, Recommendation.id)
    )
    return list(res.scalars().all())


async def find_rec_by_ticker(
    db: AsyncSession, client_id: str, ticker: str
) -> Recommendation | None:
    res = await db.execute(
        select(Recommendation)
        .where(Recommendation.client_id == client_id, Recommendation.ticker == ticker)
        .order_by(Recommendation.sort_order, Recommendation.id)
        .limit(1)
    )
    return res.scalars().first()


# --- Events ---------------------------------------------------------------
async def list_events(db: AsyncSession) -> list[MarketEvent]:
    res = await db.execute(
        select(MarketEvent).order_by(MarketEvent.sort_order, MarketEvent.id)
    )
    return list(res.scalars().all())


async def get_event(db: AsyncSession, event_id: str) -> MarketEvent | None:
    return await db.get(MarketEvent, event_id)


async def find_event_by_ticker(db: AsyncSession, ticker: str) -> MarketEvent | None:
    # Only a handful of events exist; scanning their `affected` arrays in Python
    # mirrors the frontend's Array.find and avoids JSONB-operator portability quirks.
    for e in await list_events(db):
        if any(a.get("ticker") == ticker for a in e.affected):
            return e
    return None


# --- KPIs -----------------------------------------------------------------
async def get_kpis(db: AsyncSession) -> dict[str, Any]:
    count = await db.scalar(select(func.count()).select_from(Client))
    aum = await db.scalar(select(func.coalesce(func.sum(Client.aum), 0.0)))
    metric = await db.get(BookMetric, 1)
    return {
        "clients": int(count or 0),
        "aum": float(aum or 0.0),
        "netNewMoney": float(metric.net_new_money) if metric else 0.0,
        "profitability": float(metric.profitability) if metric else 0.0,
    }
