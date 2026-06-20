"""
ORM row -> camelCase dict.

The frontend reads camelCase keys (riskScore, preferredChannel, whyClient,
counterArguments, exposurePct, ...). Nested blobs are already stored in JSONB
in that shape, so they pass straight through; only the scalar columns need
mapping. Building dicts explicitly (rather than relying on Pydantic alias/ORM
magic) keeps the wire contract unambiguous and easy to eyeball against the
.tsx files.
"""

from __future__ import annotations

from typing import Any

from .models import Client, MarketEvent, Recommendation


def serialize_client(c: Client) -> dict[str, Any]:
    return {
        "id": c.id,
        "name": c.name,
        "segment": c.segment,
        "domicile": c.domicile,
        "timezone": c.timezone,
        "archetype": c.archetype,
        "strategy": c.strategy,
        "mandate": c.mandate,
        "aum": c.aum,
        "riskScore": c.risk_score,
        "preferredChannel": c.preferred_channel,
        "communicationStyle": c.communication_style,
        "workingHours": c.working_hours,
        "hasAssistant": c.has_assistant,
        "assistantName": c.assistant_name,
        "avatar": c.avatar,
        "portfolio": c.portfolio,
        "dna": c.dna,
    }


def serialize_recommendation(r: Recommendation) -> dict[str, Any]:
    out: dict[str, Any] = {
        "id": r.id,
        "clientId": r.client_id,
        "ticker": r.ticker,
        "priority": r.priority,
        "category": r.category,
        "title": r.title,
        "advised": r.advised,
        "trigger": r.trigger,
        "whyClient": r.why_client,
        "whyAction": r.why_action,
        "impact": r.impact,
        "reason": r.reason,
        "compliance": r.compliance,
        "outreach": r.outreach,
    }
    # Optional sections: include only when present so the UI's `?.`/`&&` guards
    # behave exactly as they do against the original mock data.
    if r.confidence is not None:
        out["confidence"] = r.confidence
    if r.counter_arguments is not None:
        out["counterArguments"] = r.counter_arguments
    if r.alternatives is not None:
        out["alternatives"] = r.alternatives
    if r.past_track is not None:
        out["pastTrack"] = r.past_track
    if r.revenue_impact is not None:
        out["revenueImpact"] = r.revenue_impact
    if r.personal_impact is not None:
        out["personalImpact"] = r.personal_impact
    return out


def serialize_event(e: MarketEvent) -> dict[str, Any]:
    return {
        "id": e.id,
        "kind": e.kind,
        "category": e.category,
        "title": e.title,
        "summary": e.summary,
        "date": e.date,
        "severity": e.severity,
        "affected": e.affected,
    }
