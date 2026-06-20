"""
Data model for the AURA RM workspace.

Design notes
------------
The frontend (clients.tsx, index.tsx, recommendations.$id.tsx, events.$id.tsx,
copilot.tsx) consumes deeply nested, largely read-only documents: a client's
`dna`, a `portfolio`, a recommendation's `reason`/`confidence`/`outreach`, an
event's `affected` list. Normalising every leaf of those into ~20 tables buys
nothing here (they are always read as a whole, per parent row) and would make
the seed unmaintainable.

So we keep the *queryable* attributes as real columns -- the things the route
helpers filter on: client id, recommendation id + client_id + ticker
(findRecByTicker), event id + ticker (findEventByTicker), priority, category --
and store the rich nested blobs as PostgreSQL JSONB, in the precise camelCase
shape the components expect. JSONB is a first-class, indexable Postgres type,
so this stays fully relational where it matters and document-shaped where the
UI wants documents.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Client(Base):
    __tablename__ = "clients"

    id: Mapped[str] = mapped_column(String, primary_key=True)  # e.g. "c-schneider"
    name: Mapped[str]
    segment: Mapped[str]
    domicile: Mapped[str]
    timezone: Mapped[str]
    archetype: Mapped[str]
    strategy: Mapped[str]
    mandate: Mapped[str]
    aum: Mapped[float]                         # millions CHF
    risk_score: Mapped[int]                    # 0-10  -> riskScore
    preferred_channel: Mapped[str]             # Channel  -> preferredChannel
    communication_style: Mapped[str]           # -> communicationStyle
    working_hours: Mapped[str]                 # -> workingHours
    has_assistant: Mapped[bool] = mapped_column(default=False)   # -> hasAssistant
    assistant_name: Mapped[str | None] = mapped_column(default=None)  # -> assistantName
    avatar: Mapped[str | None] = mapped_column(default=None)

    # { allocation: [...], holdings: [...] }
    portfolio: Mapped[dict[str, Any]] = mapped_column(JSONB)
    # full Client DNA document (values, personal, timeline, media, crm, ...)
    dna: Mapped[dict[str, Any]] = mapped_column(JSONB)

    recommendations: Mapped[list["Recommendation"]] = relationship(
        back_populates="client", cascade="all, delete-orphan"
    )


class Recommendation(Base):
    __tablename__ = "recommendations"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    client_id: Mapped[str] = mapped_column(ForeignKey("clients.id"), index=True)
    # Optional instrument this rec is "about" -> powers findRecByTicker(clientId, ticker)
    ticker: Mapped[str | None] = mapped_column(String, index=True, default=None)

    priority: Mapped[str] = mapped_column(index=True)   # High | Medium | Low
    category: Mapped[str] = mapped_column(index=True)   # Reputational | Macro | ...
    title: Mapped[str]
    advised: Mapped[str]
    trigger: Mapped[str]
    why_client: Mapped[str]                              # -> whyClient
    why_action: Mapped[str]                              # -> whyAction

    impact: Mapped[dict[str, Any]] = mapped_column(JSONB)       # {portfolioFit, riskDelta, expectedReturn, sectorShift}
    reason: Mapped[dict[str, Any]] = mapped_column(JSONB)       # {storyline, sources:[...]}
    compliance: Mapped[dict[str, Any]] = mapped_column(JSONB)   # {mandateOk, suitabilityOk, cioApproved, regulatoryFlags:[]}
    outreach: Mapped[dict[str, Any]] = mapped_column(JSONB)     # {channel, style, subject, message, timing, timingReason, variants:[...]}

    # Optional sections -- omitted from the response when null.
    confidence: Mapped[dict[str, Any] | None] = mapped_column(JSONB, default=None)
    counter_arguments: Mapped[list[str] | None] = mapped_column(JSONB, default=None)   # -> counterArguments
    alternatives: Mapped[list[dict[str, Any]] | None] = mapped_column(JSONB, default=None)
    past_track: Mapped[dict[str, Any] | None] = mapped_column(JSONB, default=None)      # -> pastTrack
    revenue_impact: Mapped[dict[str, Any] | None] = mapped_column(JSONB, default=None)  # -> revenueImpact
    personal_impact: Mapped[dict[str, Any] | None] = mapped_column(JSONB, default=None) # -> personalImpact

    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    client: Mapped["Client"] = relationship(back_populates="recommendations")


class MarketEvent(Base):
    __tablename__ = "market_events"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    kind: Mapped[str]            # "Opportunity" | "Risk"
    category: Mapped[str]        # Reputational | Macro | Opportunity | ...
    title: Mapped[str]
    summary: Mapped[str]
    date: Mapped[str]            # display string, e.g. "20 Jun"
    severity: Mapped[str]        # High | Medium | Low

    # list of affected entries:
    #   { clientId, ticker, exposurePct?, exposureChf?, fitScore?, fitReason?, suggestedAllocChf? }
    affected: Mapped[list[dict[str, Any]]] = mapped_column(JSONB)

    sort_order: Mapped[int] = mapped_column(Integer, default=0)


class BookMetric(Base):
    """Single-row table for figures that cannot be derived from the book itself."""

    __tablename__ = "book_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    net_new_money: Mapped[float]    # millions CHF, YTD   -> netNewMoney
    profitability: Mapped[float]    # % of AUM, TTM
