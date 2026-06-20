"""
Seed the AURA database with a complete, internally-consistent book.

Run:   python -m app.seed       (idempotent -- clears and reinserts)

Cross-linking that the routes rely on, and which this seed satisfies:
  * Schneider holds NVDA (flagged) -> rec r-nvda-schneider (ticker NVDA)
  * Huber holds AMZN (flagged)      -> rec r-amzn-huber (ticker AMZN)
  * Raeber/Ammann hold AMZN (flagged), no rec -> resolve to event e-amazon
  * e-amazon.affected tickers = AMZN  -> findEventByTicker("AMZN")
  * Opportunity e-privatecredit fits Ammann + Schneider
"""

from __future__ import annotations

import asyncio

from sqlalchemy import delete

from .database import SessionLocal, init_db
from .models import BookMetric, Client, MarketEvent, Recommendation

EXPLICIT = "Explicit"
PATTERN = "Pattern"
INFERRED = "Inferred"


# ===========================================================================
# CLIENTS
# ===========================================================================
CLIENTS = [
    {
        "id": "c-schneider",
        "name": "Eugen Schneider",
        "segment": "UHNW",
        "domicile": "Zug, CH",
        "timezone": "CET",
        "archetype": "The Steward",
        "strategy": "Balanced CHF",
        "mandate": "Discretionary",
        "aum": 24.5,
        "risk_score": 5,
        "preferred_channel": "Email",
        "communication_style": "Values-driven",
        "working_hours": "08:00–17:00 CET",
        "has_assistant": True,
        "assistant_name": "Frau Brunner",
        "avatar": None,
        "portfolio": {
            "allocation": [
                {"name": "Equities", "value": 46, "target": 40},
                {"name": "Fixed income", "value": 31, "target": 35},
                {"name": "Alternatives", "value": 12, "target": 12},
                {"name": "Cash", "value": 11, "target": 13},
            ],
            "holdings": [
                {
                    "ticker": "NVDA", "name": "NVIDIA Corp", "sector": "Technology",
                    "instrumentType": "Equity", "isin": "US67066G1040", "valor": "994529",
                    "primaryMic": "XNAS", "venueCcy": "USD", "weight": 11.2,
                    "alert": "Single-name 11.2% breaches 8% concentration limit",
                    "lastPrice": {"value": 168.42, "ccy": "USD", "pctDay": 1.8, "asOf": "20 Jun"},
                },
                {
                    "ticker": "NESN", "name": "Nestlé SA", "sector": "Consumer staples",
                    "instrumentType": "Equity", "isin": "CH0038863350", "valor": "3886335",
                    "primaryMic": "XSWX", "venueCcy": "CHF", "weight": 9.4,
                    "lastPrice": {"value": 79.10, "ccy": "CHF", "pctDay": -0.4, "asOf": "20 Jun"},
                },
                {
                    "ticker": "ROG", "name": "Roche Holding AG", "sector": "Healthcare",
                    "instrumentType": "Equity", "isin": "CH0012032048", "valor": "1203204",
                    "primaryMic": "XSWX", "venueCcy": "CHF", "weight": 8.1,
                    "lastPrice": {"value": 254.30, "ccy": "CHF", "pctDay": 0.6, "asOf": "20 Jun"},
                },
                {
                    "ticker": "CH1.5-32", "name": "Swiss Confederation 1.5% 2032",
                    "sector": "Government bond", "instrumentType": "Bond",
                    "isin": "CH0224397662", "valor": "22439766", "primaryMic": "XBRN",
                    "venueCcy": "CHF", "weight": 18.0,
                    "lastPrice": {"value": 101.20, "ccy": "CHF", "pctDay": 0.1, "asOf": "20 Jun"},
                },
                {
                    "ticker": "GLD-CH", "name": "ZKB Gold ETF (CHF)", "sector": "Commodities",
                    "instrumentType": "ETF", "isin": "CH0139101593", "valor": "13910159",
                    "primaryMic": "XSWX", "venueCcy": "CHF", "weight": 7.0,
                    "lastPrice": {"value": 232.80, "ccy": "CHF", "pctDay": 0.3, "asOf": "20 Jun"},
                },
            ],
        },
        "dna": {
            "values": [
                {"label": "Stewardship over speculation", "weight": 9, "confidence": EXPLICIT},
                {"label": "Clean governance", "weight": 8, "confidence": EXPLICIT},
                {"label": "Swiss-domestic preference", "weight": 7, "confidence": PATTERN},
                {"label": "Discretion & privacy", "weight": 9, "confidence": EXPLICIT},
            ],
            "wealthSource": "Third-generation owner of a Zug precision-instruments firm, partial sale 2019.",
            "philanthropy": ["Schneider Family Foundation (vocational training)"],
            "interests": ["Alpine hiking", "Vintage watches", "Choral music"],
            "personal": {
                "voice": "I don't need to beat the market. I need to not embarrass my grandchildren.",
                "family": [
                    {"name": "Margrit Schneider", "relation": "Spouse", "note": "Co-trustee of the foundation"},
                    {"name": "Lukas Schneider", "relation": "Son", "note": "Runs the operating company"},
                    {"name": "Annika", "relation": "Granddaughter", "note": "Studying medicine in Bern"},
                ],
                "lastPersonalTouch": {"date": "14 May", "text": "Sent a note on Annika's exam results; he replied warmly."},
                "keyDates": [
                    {"date": "03 Mar", "label": "Eugen's birthday (72)", "kind": "Birthday"},
                    {"date": "21 Jun", "label": "Wedding anniversary (45y)", "kind": "Anniversary"},
                    {"date": "09 Nov", "label": "Father's memorial", "kind": "Memorial"},
                ],
                "ritualsAndLoves": ["Morning espresso before markets open", "Handwritten thank-you cards"],
                "conversationStarters": ["The new Patek perpetual calendar", "Foundation's apprenticeship cohort"],
                "giftNotes": "Never extravagant. A good book on Swiss watchmaking lands far better than wine.",
                "neverForget": ["Margrit's name (do not mistype)", "He grieves his father each November — go gentle"],
            },
            "successionStatus": "Plan drafted, not yet signed; Lukas to inherit operating stake.",
            "preferences": ["Quarterly review in person", "No weekend contact"],
            "sensitivities": ["US mega-cap tech overexposure", "Anything that reads as a sales push"],
            "dos": ["Frame ideas around legacy and grandchildren", "Cite Swiss sources", "Keep it understated"],
            "donts": ["Push US tech TAA on him", "Use urgency or FOMO language", "Contact on weekends"],
            "discretion": "Foundation matters are strictly confidential; never reference family wealth in writing to third parties.",
            "kycRefresh": "due Q4 2026",
            "timeline": [
                {"date": "14 May", "type": "Note", "text": "Reiterated discomfort with the NVDA position size."},
                {"date": "28 Apr", "type": "Meeting", "text": "Quarterly review in Zug; pleased with bond ballast."},
                {"date": "12 Mar", "type": "Life", "text": "Turned 72; small family dinner."},
                {"date": "05 Feb", "type": "Trade", "text": "Added to Swiss Confederation 2032 on the dip."},
            ],
            "media": [
                {"date": "02 Jun", "title": "Foundation funds 40 new apprenticeships", "outlet": "Zuger Zeitung",
                 "summary": "Schneider Family Foundation expands vocational programme.", "sentiment": "Positive",
                 "url": None, "confidence": EXPLICIT},
            ],
            "crmTouchpoints": [
                {"date": "14 May", "direction": "Out", "channel": "Email", "durationMin": None,
                 "subject": "Note on Annika's results", "outcome": "Warm reply", "owner": "Sarah Meier"},
                {"date": "28 Apr", "direction": "In", "channel": "In-Person", "durationMin": 60,
                 "subject": "Q1 review", "outcome": "Agreed to trim NVDA over time", "owner": "Sarah Meier"},
            ],
            "netWorthMap": [
                {"label": "Mandated with us (here)", "pct": 28},
                {"label": "Operating company stake", "pct": 47},
                {"label": "Real estate (CH)", "pct": 17},
                {"label": "Other banks", "pct": 8},
            ],
            "taxDomicile": "Zug, CH — favourable cantonal rate; lump-sum not applicable.",
            "liquidityHorizon": "Long; no liquidity need for 5+ years.",
            "structures": [
                {"label": "Schneider Family Foundation", "jurisdiction": "CH (Zug)", "purpose": "Philanthropy & succession"},
            ],
            "behavioralPatterns": [
                "Sleeps on every decision; never says yes on the first call",
                "Anchors to capital preservation when markets wobble",
            ],
            "gaps": ["Updated will signing date", "Appetite for private markets co-invest"],
        },
    },
    {
        "id": "c-huber",
        "name": "Marlene Huber",
        "segment": "HNW",
        "domicile": "Zürich, CH",
        "timezone": "CET",
        "archetype": "The Protector",
        "strategy": "Defensive CHF",
        "mandate": "Advisory",
        "aum": 12.8,
        "risk_score": 3,
        "preferred_channel": "Phone",
        "communication_style": "Concise",
        "working_hours": "09:00–16:00 CET",
        "has_assistant": False,
        "assistant_name": None,
        "avatar": None,
        "portfolio": {
            "allocation": [
                {"name": "Equities", "value": 24, "target": 25},
                {"name": "Fixed income", "value": 52, "target": 50},
                {"name": "Alternatives", "value": 6, "target": 8},
                {"name": "Cash", "value": 18, "target": 17},
            ],
            "holdings": [
                {
                    "ticker": "AMZN", "name": "Amazon.com Inc", "sector": "Consumer discretionary",
                    "instrumentType": "Equity", "isin": "US0231351067", "valor": "906868",
                    "primaryMic": "XNAS", "venueCcy": "USD", "weight": 6.2,
                    "alert": "Governance overhang — CIO coverage moved to Sell",
                    "lastPrice": {"value": 201.55, "ccy": "USD", "pctDay": -2.1, "asOf": "20 Jun"},
                },
                {
                    "ticker": "NOVN", "name": "Novartis AG", "sector": "Healthcare",
                    "instrumentType": "Equity", "isin": "CH0012005267", "valor": "1200526",
                    "primaryMic": "XSWX", "venueCcy": "CHF", "weight": 7.8,
                    "lastPrice": {"value": 96.40, "ccy": "CHF", "pctDay": 0.2, "asOf": "20 Jun"},
                },
                {
                    "ticker": "CH1.5-32", "name": "Swiss Confederation 1.5% 2032",
                    "sector": "Government bond", "instrumentType": "Bond", "isin": "CH0224397662",
                    "valor": "22439766", "primaryMic": "XBRN", "venueCcy": "CHF", "weight": 26.0,
                    "lastPrice": {"value": 101.20, "ccy": "CHF", "pctDay": 0.1, "asOf": "20 Jun"},
                },
                {
                    "ticker": "IGCORP", "name": "iShares CHF Corp Bond ETF", "sector": "Corporate bond",
                    "instrumentType": "ETF", "isin": "CH0226976816", "valor": "22697681",
                    "primaryMic": "XSWX", "venueCcy": "CHF", "weight": 22.0,
                    "lastPrice": {"value": 104.05, "ccy": "CHF", "pctDay": 0.0, "asOf": "20 Jun"},
                },
            ],
        },
        "dna": {
            "values": [
                {"label": "Capital preservation", "weight": 10, "confidence": EXPLICIT},
                {"label": "Simplicity", "weight": 8, "confidence": PATTERN},
                {"label": "Independence", "weight": 7, "confidence": EXPLICIT},
            ],
            "wealthSource": "Widow of a Zürich notary; inheritance plus property.",
            "philanthropy": ["Local animal shelter (small, recurring)"],
            "interests": ["Gardening", "Opera", "Her two cats"],
            "personal": {
                "voice": "Just tell me the number and whether I should worry. No jargon.",
                "family": [
                    {"name": "Thomas Huber", "relation": "Late husband", "note": "Passed 2021"},
                    {"name": "Sophie", "relation": "Daughter", "note": "Lives in Vienna, teacher"},
                ],
                "lastPersonalTouch": {"date": "02 May", "text": "Asked after her recovering cat; she appreciated it."},
                "keyDates": [
                    {"date": "18 Aug", "label": "Marlene's birthday (68)", "kind": "Birthday"},
                    {"date": "11 Oct", "label": "Thomas's memorial", "kind": "Memorial"},
                ],
                "ritualsAndLoves": ["A phone call beats any email", "Opera season tickets each autumn"],
                "conversationStarters": ["Her garden in spring", "Vienna State Opera programme"],
                "giftNotes": "A handwritten card on Thomas's memorial is remembered all year.",
                "neverForget": ["She is recently widowed — patience over efficiency", "Do not email when a call will do"],
            },
            "successionStatus": "Simple will; Sophie sole beneficiary.",
            "preferences": ["Call, don't email", "Short calls, one decision at a time"],
            "sensitivities": ["Volatility", "Feeling rushed", "Complex products"],
            "dos": ["Call her", "State the number first", "Reassure on safety"],
            "donts": ["Send long emails", "Stack multiple asks in one call", "Use market jargon"],
            "discretion": "Sensitive about widowhood; keep references gentle and private.",
            "kycRefresh": "current",
            "timeline": [
                {"date": "02 May", "type": "Note", "text": "Cat recovering; warm short call."},
                {"date": "10 Apr", "type": "Meeting", "text": "Phone review; reaffirmed defensive stance."},
            ],
            "media": [],
            "crmTouchpoints": [
                {"date": "02 May", "direction": "Out", "channel": "Phone", "durationMin": 8,
                 "subject": "Check-in", "outcome": "Reassured, no action", "owner": "Sarah Meier"},
            ],
            "netWorthMap": [
                {"label": "Mandated with us (here)", "pct": 61},
                {"label": "Zürich apartment", "pct": 31},
                {"label": "Cash at retail bank", "pct": 8},
            ],
            "taxDomicile": "Zürich, CH.",
            "liquidityHorizon": "Medium; values an accessible cash buffer.",
            "structures": [],
            "behavioralPatterns": ["Calls when anxious", "Defers decisions to the next call"],
            "gaps": ["Whether she wants to gift to Sophie during her lifetime"],
        },
    },
    {
        "id": "c-raeber",
        "name": "Dr. Anton Räber",
        "segment": "HNW",
        "domicile": "Basel, CH",
        "timezone": "CET",
        "archetype": "The Academic",
        "strategy": "Defensive CHF",
        "mandate": "Advisory",
        "aum": 8.6,
        "risk_score": 2,
        "preferred_channel": "In-Person",
        "communication_style": "Values-driven",
        "working_hours": "10:00–18:00 CET",
        "has_assistant": False,
        "assistant_name": None,
        "avatar": None,
        "portfolio": {
            "allocation": [
                {"name": "Equities", "value": 20, "target": 22},
                {"name": "Fixed income", "value": 48, "target": 48},
                {"name": "Alternatives", "value": 10, "target": 10},
                {"name": "Cash", "value": 22, "target": 20},
            ],
            "holdings": [
                {
                    "ticker": "AMZN", "name": "Amazon.com Inc", "sector": "Consumer discretionary",
                    "instrumentType": "Equity", "isin": "US0231351067", "valor": "906868",
                    "primaryMic": "XNAS", "venueCcy": "USD", "weight": 4.1,
                    "alert": "Governance overhang — labour-practices review",
                    "lastPrice": {"value": 201.55, "ccy": "USD", "pctDay": -2.1, "asOf": "20 Jun"},
                },
                {
                    "ticker": "ESGW", "name": "UBS MSCI World SRI ETF", "sector": "Diversified equity",
                    "instrumentType": "ETF", "isin": "IE00BK1PV551", "valor": "40510160",
                    "primaryMic": "XSWX", "venueCcy": "CHF", "weight": 12.0,
                    "lastPrice": {"value": 88.20, "ccy": "CHF", "pctDay": -0.3, "asOf": "20 Jun"},
                },
                {
                    "ticker": "GREENB", "name": "Cantonal Green Bond 2.0% 2030", "sector": "Government bond",
                    "instrumentType": "Bond", "isin": "CH0578889551", "valor": "57888955",
                    "primaryMic": "XBRN", "venueCcy": "CHF", "weight": 24.0,
                    "lastPrice": {"value": 99.80, "ccy": "CHF", "pctDay": 0.1, "asOf": "20 Jun"},
                },
            ],
        },
        "dna": {
            "values": [
                {"label": "Ethical alignment (ESG)", "weight": 10, "confidence": EXPLICIT},
                {"label": "Evidence & rigour", "weight": 9, "confidence": EXPLICIT},
                {"label": "Low risk", "weight": 8, "confidence": EXPLICIT},
            ],
            "wealthSource": "Retired chemistry professor; patents and a modest inheritance.",
            "philanthropy": ["University scholarship endowment", "Climate research donations"],
            "interests": ["Classical philosophy", "Cycling", "Birdwatching"],
            "personal": {
                "voice": "Show me the methodology. If the ESG screen is marketing, I'll know.",
                "family": [
                    {"name": "Elisabeth Räber", "relation": "Spouse", "note": "Retired librarian"},
                ],
                "lastPersonalTouch": {"date": "20 Apr", "text": "Discussed a bird migration paper over coffee."},
                "keyDates": [
                    {"date": "07 Jul", "label": "Anton's birthday (70)", "kind": "Birthday"},
                    {"date": "01 Sep", "label": "Academic year — likes a review then", "kind": "Milestone"},
                ],
                "ritualsAndLoves": ["Coffee meetings, never video calls", "Detailed written follow-ups"],
                "conversationStarters": ["His latest birdwatching trip", "ESG methodology debates"],
                "giftNotes": "A serious book or a donation in his name; never anything flashy.",
                "neverForget": ["He fact-checks claims — be precise or don't say it"],
            },
            "successionStatus": "Endowment-focused; estate largely pledged to the university.",
            "preferences": ["Meet in person in Basel", "Provide sources for every claim"],
            "sensitivities": ["Greenwashing", "Unsubstantiated performance claims"],
            "dos": ["Bring methodology", "Cite peer-reviewed or primary sources", "Meet in person"],
            "donts": ["Greenwash an ESG product", "Hand-wave on data", "Rush him"],
            "discretion": "Comfortable being public about philanthropy; private about health.",
            "kycRefresh": "current",
            "timeline": [
                {"date": "20 Apr", "type": "Meeting", "text": "Coffee in Basel; reviewed ESG sleeve."},
                {"date": "15 Feb", "type": "Note", "text": "Questioned an ETF's SRI screen — wants the index rules."},
            ],
            "media": [
                {"date": "11 May", "title": "Emeritus professor endows climate scholarship", "outlet": "Universität Basel",
                 "summary": "Räber funds three PhD positions in atmospheric chemistry.", "sentiment": "Positive",
                 "url": None, "confidence": EXPLICIT},
            ],
            "crmTouchpoints": [
                {"date": "20 Apr", "direction": "In", "channel": "In-Person", "durationMin": 75,
                 "subject": "ESG sleeve review", "outcome": "Requested index methodology", "owner": "Sarah Meier"},
            ],
            "netWorthMap": [
                {"label": "Mandated with us (here)", "pct": 54},
                {"label": "University endowment pledge", "pct": 30},
                {"label": "Basel home", "pct": 16},
            ],
            "taxDomicile": "Basel-Stadt, CH.",
            "liquidityHorizon": "Long; minimal spending needs.",
            "structures": [],
            "behavioralPatterns": ["Reads everything before deciding", "Rewards rigour with loyalty"],
            "gaps": ["Whether the endowment timing could be accelerated"],
        },
    },
    {
        "id": "c-ammann",
        "name": "Lina Ammann",
        "segment": "UHNW",
        "domicile": "Genève, CH",
        "timezone": "CET",
        "archetype": "The Builder",
        "strategy": "Growth CHF",
        "mandate": "Discretionary",
        "aum": 41.2,
        "risk_score": 7,
        "preferred_channel": "WhatsApp",
        "communication_style": "Numbers-first",
        "working_hours": "07:00–21:00 CET",
        "has_assistant": True,
        "assistant_name": "Marco",
        "avatar": None,
        "portfolio": {
            "allocation": [
                {"name": "Equities", "value": 58, "target": 55},
                {"name": "Fixed income", "value": 14, "target": 15},
                {"name": "Alternatives", "value": 22, "target": 22},
                {"name": "Cash", "value": 6, "target": 8},
            ],
            "holdings": [
                {
                    "ticker": "AMZN", "name": "Amazon.com Inc", "sector": "Consumer discretionary",
                    "instrumentType": "Equity", "isin": "US0231351067", "valor": "906868",
                    "primaryMic": "XNAS", "venueCcy": "USD", "weight": 5.5,
                    "alert": "Governance overhang — CIO Sell across mandates",
                    "lastPrice": {"value": 201.55, "ccy": "USD", "pctDay": -2.1, "asOf": "20 Jun"},
                },
                {
                    "ticker": "NVDA", "name": "NVIDIA Corp", "sector": "Technology",
                    "instrumentType": "Equity", "isin": "US67066G1040", "valor": "994529",
                    "primaryMic": "XNAS", "venueCcy": "USD", "weight": 7.4,
                    "lastPrice": {"value": 168.42, "ccy": "USD", "pctDay": 1.8, "asOf": "20 Jun"},
                },
                {
                    "ticker": "UBSG", "name": "UBS Group AG", "sector": "Financials",
                    "instrumentType": "Equity", "isin": "CH0244767585", "valor": "24476758",
                    "primaryMic": "XSWX", "venueCcy": "CHF", "weight": 6.0,
                    "lastPrice": {"value": 28.10, "ccy": "CHF", "pctDay": 0.9, "asOf": "20 Jun"},
                },
                {
                    "ticker": "PEFUND", "name": "Partners Group Direct Equity", "sector": "Private equity",
                    "instrumentType": "Fund", "isin": "CH0405871661", "valor": "40587166",
                    "primaryMic": None, "venueCcy": "CHF", "weight": 14.0,
                    "lastPrice": {"value": 1284.00, "ccy": "CHF", "pctDay": None, "asOf": "31 May"},
                },
            ],
        },
        "dna": {
            "values": [
                {"label": "Compounding & growth", "weight": 9, "confidence": EXPLICIT},
                {"label": "Speed of decision", "weight": 8, "confidence": PATTERN},
                {"label": "Access to deals", "weight": 8, "confidence": EXPLICIT},
            ],
            "wealthSource": "Founder of a Geneva fintech, exited 2022; active angel investor.",
            "philanthropy": ["Women-in-tech mentorship fund"],
            "interests": ["Trail running", "Startups", "Modern art"],
            "personal": {
                "voice": "Bring me the number and the edge. If it's good, I'll move today.",
                "family": [
                    {"name": "Noah", "relation": "Partner", "note": "Architect"},
                    {"name": "Mia", "relation": "Daughter", "note": "Age 4"},
                ],
                "lastPersonalTouch": {"date": "30 May", "text": "Congratulated her on a marathon PB via WhatsApp."},
                "keyDates": [
                    {"date": "22 Sep", "label": "Lina's birthday (39)", "kind": "Birthday"},
                    {"date": "05 May", "label": "Company exit anniversary", "kind": "Milestone"},
                ],
                "ritualsAndLoves": ["WhatsApp voice notes", "Early-morning runs before calls"],
                "conversationStarters": ["Her next race", "AI startup landscape", "A new gallery opening"],
                "giftNotes": "Experiences over objects — a race entry or a gallery preview.",
                "neverForget": ["She moves fast — slow process frustrates her", "Route via Marco for scheduling"],
            },
            "successionStatus": "Young family; estate planning just beginning.",
            "preferences": ["WhatsApp, terse", "Numbers and edge up front", "Route logistics via Marco"],
            "sensitivities": ["Slow process", "Being talked down to", "Hidden fees"],
            "dos": ["Lead with the number", "Offer access/co-invest", "Be fast and direct"],
            "donts": ["Over-explain", "Bury the ask", "Be vague on fees"],
            "discretion": "Happy to be public about the fund; private about her daughter.",
            "kycRefresh": "due Q3 2026",
            "timeline": [
                {"date": "30 May", "type": "Life", "text": "Marathon personal best in Lausanne."},
                {"date": "18 May", "type": "Trade", "text": "Topped up Partners Group direct equity sleeve."},
                {"date": "02 May", "type": "Meeting", "text": "Call on private-credit appetite — keen."},
            ],
            "media": [
                {"date": "08 Jun", "title": "Ex-fintech founder backs three AI seed rounds", "outlet": "Bloomberg",
                 "summary": "Ammann leads angel syndicate in Geneva AI startups.", "sentiment": "Positive",
                 "url": None, "confidence": PATTERN},
            ],
            "crmTouchpoints": [
                {"date": "30 May", "direction": "Out", "channel": "WhatsApp", "durationMin": None,
                 "subject": "Marathon congrats", "outcome": "Thumbs-up reply", "owner": "Sarah Meier"},
                {"date": "02 May", "direction": "In", "channel": "Phone", "durationMin": 18,
                 "subject": "Private credit interest", "outcome": "Wants to see the next CHF-hedged fund", "owner": "Sarah Meier"},
            ],
            "netWorthMap": [
                {"label": "Mandated with us (here)", "pct": 38},
                {"label": "Angel / startup stakes", "pct": 34},
                {"label": "Other bank (US)", "pct": 18},
                {"label": "Property (Geneva, Verbier)", "pct": 10},
            ],
            "taxDomicile": "Genève, CH.",
            "liquidityHorizon": "Mixed; keeps dry powder for deals.",
            "structures": [
                {"label": "Ammann Ventures SA", "jurisdiction": "CH (Geneva)", "purpose": "Angel investing vehicle"},
            ],
            "behavioralPatterns": ["Decides fast on strong numbers", "Rewards access to scarce deals"],
            "gaps": ["Total off-bank startup exposure", "Estate plan for Mia"],
        },
    },
]


# ===========================================================================
# RECOMMENDATIONS
# ===========================================================================
RECOMMENDATIONS = [
    {
        "id": "r-nvda-schneider",
        "client_id": "c-schneider",
        "ticker": "NVDA",
        "priority": "High",
        "category": "Concentration",
        "title": "Trim NVDA back under the single-name limit",
        "advised": "Reduce NVDA from 11.2% to 7.5% over two tranches, redeploy into Swiss large-cap quality and the bond sleeve.",
        "trigger": "NVDA rallied 18% this quarter, pushing the position to 11.2% — past the 8% single-name discretionary limit.",
        "why_client": "Eugen has twice told you he's uncomfortable with US mega-cap tech dominating his sleeve. This breaches both his comfort and the mandate.",
        "why_action": "Trimming restores compliance and books gains, while staying invested in a name he otherwise tolerates. A staged exit avoids signalling and tax bunching.",
        "impact": {"portfolioFit": 86, "riskDelta": "−0.4", "expectedReturn": "−0.2% / +stability", "sectorShift": "Tech 23% → 18%"},
        "reason": {
            "storyline": "The position breached the 8% concentration limit on 12 Jun [1]. CIO maintains a Hold, not a Buy, at current valuations [2], and Eugen's stated preference is to cap US tech exposure [3].",
            "sources": [
                {"label": "Concentration breach report", "outlet": "Internal Risk", "excerpt": "Single-name NVDA at 11.2% vs 8% limit.", "date": "12 Jun", "url": None},
                {"label": "CIO equity note", "outlet": "CIO Office", "excerpt": "Semis: Hold; valuations price in flawless execution.", "date": "09 Jun", "url": None},
                {"label": "Client review minutes", "outlet": "CRM", "excerpt": "Client reiterated discomfort with US tech weight.", "date": "28 Apr", "url": None},
            ],
        },
        "confidence": {
            "score": 88,
            "dataFreshness": "Prices as of 20 Jun close; mandate limits current.",
            "modelNote": "Flagged the breach from the risk feed and matched it to the client's stated US-tech sensitivity in CRM minutes.",
            "assumptions": ["Two-tranche exit avoids market impact", "No imminent NVDA catalyst before next open"],
            "unknowns": ["Eugen's current capital-gains position for the year", "Whether he'd prefer a fuller exit"],
        },
        "counter_arguments": [
            "NVDA momentum is strong; trimming may forgo near-term upside.",
            "A single-name cap is a blunt tool if the thesis is intact.",
        ],
        "alternatives": [
            {"option": "Collar the position with options", "whyNot": "Adds complexity Eugen dislikes; advisory mandate friction."},
            {"option": "Full exit now", "whyNot": "Larger tax event and signals a view he doesn't hold."},
        ],
        "past_track": {"similarCases": 7, "hitRate": "6/7 reduced drawdown vs hold", "lastExample": "Trimmed MSFT for a similar profile in Q4 2025"},
        "revenue_impact": {"feesChf": "~CHF 4.2k transaction + retained mandate fee", "crossSell": "Redeploy into in-house Swiss quality fund", "retentionLift": "Acting on his stated concern strengthens trust ahead of KYC refresh."},
        "personal_impact": {"angle": "Legacy & peace of mind", "story": "He's said he doesn't want to 'embarrass his grandchildren' — capping speculative tech is exactly the stewardship he values."},
        "compliance": {"mandateOk": True, "suitabilityOk": True, "cioApproved": True, "regulatoryFlags": []},
        "outreach": {
            "channel": "Email",
            "style": "Values-driven",
            "subject": "A small adjustment to keep your portfolio in shape",
            "message": "Dear Eugen,\n\nNVIDIA's run has pushed it to 11.2% of your portfolio, a touch above the limit we agreed to keep on any single name. I'd like to trim it back toward 7.5% in two steps and move the proceeds into Swiss quality and your bond sleeve.\n\nNothing about your strategy or risk profile changes — this simply keeps things tidy and in line with what you've told me. Happy to walk you through it whenever suits.\n\nWarm regards,\nSarah",
            "timing": "Tuesday morning, before markets open",
            "timingReason": "Eugen reads email with his morning espresso and dislikes weekend or rushed contact.",
            "variants": [
                {"style": "Values-driven", "label": "Stewardship framing", "subject": "A small adjustment to keep your portfolio in shape",
                 "message": "Dear Eugen,\n\nNVIDIA's run has pushed it to 11.2% of your portfolio, a little above the single-name limit we agreed. I'd like to trim toward 7.5% in two steps and redeploy into Swiss quality and your bonds. Your strategy and risk profile don't change.\n\nHappy to talk it through.\n\nWarm regards,\nSarah",
                 "bestFor": ["Email", "In-Person"]},
                {"style": "Concise", "label": "Just the facts", "subject": "NVDA position — proposed trim",
                 "message": "Dear Eugen, NVDA is at 11.2% (limit 8%). Proposal: trim to 7.5% over two tranches, redeploy to Swiss quality + bonds. No change to strategy or risk. Your nod to proceed?\n\nSarah",
                 "bestFor": ["Email", "Assistant"]},
            ],
        },
        "sort_order": 1,
    },
    {
        "id": "r-amzn-huber",
        "client_id": "c-huber",
        "ticker": "AMZN",
        "priority": "High",
        "category": "Reputational",
        "title": "Exit AMZN ahead of the governance overhang",
        "advised": "Exit the full 6.2% AMZN position at the next open; hold proceeds in cash pending a same-strategy redeployment.",
        "trigger": "An EU labour-practices investigation broke this week; CIO moved AMZN coverage to Sell across mandates.",
        "why_client": "Marlene is defensive and dislikes headline risk. A name under regulatory scrutiny is exactly what unsettles her.",
        "why_action": "A clean exit removes reputational and price risk now; cash is a comfortable holding for her until we redeploy into defensive names.",
        "impact": {"portfolioFit": 90, "riskDelta": "−0.3", "expectedReturn": "neutral", "sectorShift": "US equity 18% → 12%"},
        "reason": {
            "storyline": "An EU investigation into warehouse labour practices opened this week [1], and the CIO moved coverage to Sell [2]. Marlene's mandate is defensive with low tolerance for headline risk [3].",
            "sources": [
                {"label": "EU opens labour probe into Amazon", "outlet": "Reuters", "excerpt": "Commission to review warehouse working conditions.", "date": "18 Jun", "url": None},
                {"label": "CIO coverage change", "outlet": "CIO Office", "excerpt": "AMZN moved to Sell pending clarity.", "date": "19 Jun", "url": None},
                {"label": "Client risk profile", "outlet": "CRM", "excerpt": "Low volatility tolerance; values capital preservation.", "date": "10 Apr", "url": None},
            ],
        },
        "confidence": {
            "score": 82,
            "dataFreshness": "News and CIO note as of 19 Jun; price as of 20 Jun.",
            "modelNote": "Linked the breaking event to her holding and matched against her defensive mandate.",
            "assumptions": ["Investigation creates multi-week overhang", "Cash is acceptable to her short-term"],
            "unknowns": ["How quickly the probe resolves", "Whether she'd rather hold through it"],
        },
        "counter_arguments": ["Investigations sometimes resolve with no material impact.", "Selling on headlines can lock in a dip."],
        "alternatives": [{"option": "Hold and monitor", "whyNot": "Leaves her exposed to exactly the headline risk she dislikes."}],
        "compliance": {"mandateOk": True, "suitabilityOk": True, "cioApproved": True, "regulatoryFlags": []},
        "outreach": {
            "channel": "Phone",
            "style": "Concise",
            "subject": "Quick call about one position",
            "message": "Hi Marlene — Sarah. Quick one: there's a regulatory cloud over Amazon and our CIO has moved it to Sell. It's 6.2% of your portfolio. I'd like to sell it at the next open and hold the cash until we pick a safe replacement. Shall I go ahead?",
            "timing": "Late morning, within working hours",
            "timingReason": "Marlene strongly prefers a short phone call to email and dislikes being rushed.",
            "variants": [
                {"style": "Concise", "label": "Phone script", "subject": "Quick call about one position",
                 "message": "Hi Marlene — Sarah. Regulatory cloud over Amazon; CIO moved it to Sell. It's 6.2% of your portfolio. I'd sell at the next open and hold cash until we pick a safe replacement. Go ahead?",
                 "bestFor": ["Phone"]},
            ],
        },
        "sort_order": 2,
    },
    {
        "id": "r-credit-ammann",
        "client_id": "c-ammann",
        "ticker": None,
        "priority": "Medium",
        "category": "Opportunity",
        "title": "Allocate to the new CHF-hedged private credit fund",
        "advised": "Start a CHF 1.5M allocation to the CIO-approved private credit fund from cash and a small equity trim.",
        "trigger": "A new CIO-approved, CHF-hedged private credit vehicle just opened — and Lina asked to see exactly this in May.",
        "why_client": "Lina explicitly requested the next CHF-hedged private-credit fund and has the alternatives appetite and dry powder for it.",
        "why_action": "It adds an uncorrelated, yield-generating sleeve that fits her growth mandate and uses idle cash productively.",
        "impact": {"portfolioFit": 91, "riskDelta": "+0.1", "expectedReturn": "+0.6% blended yield", "sectorShift": "Alternatives 22% → 25%"},
        "reason": {
            "storyline": "A CIO-approved CHF-hedged private credit fund opened to allocations [1], matching Lina's explicit May request [2]; she holds ample cash and alternatives headroom [3].",
            "sources": [
                {"label": "Private credit fund launch", "outlet": "Product Office", "excerpt": "CHF-hedged, senior secured, quarterly liquidity.", "date": "16 Jun", "url": None},
                {"label": "Client call notes", "outlet": "CRM", "excerpt": "Wants to see the next CHF-hedged private-credit fund.", "date": "02 May", "url": None},
                {"label": "Allocation headroom", "outlet": "Internal", "excerpt": "Alternatives 22% vs 22% target; cash above target.", "date": "20 Jun", "url": None},
            ],
        },
        "confidence": {
            "score": 84,
            "dataFreshness": "Fund terms as of 16 Jun; allocation as of 20 Jun.",
            "modelNote": "Matched a new approved product to a logged, explicit client request.",
            "assumptions": ["She funds from cash + small equity trim", "Quarterly liquidity is acceptable"],
            "unknowns": ["Her preferred ticket size", "Any competing off-bank commitment this quarter"],
        },
        "alternatives": [{"option": "Listed credit ETF", "whyNot": "Lower yield and no access premium; she values scarce access."}],
        "past_track": {"similarCases": 5, "hitRate": "5/5 funded when pre-requested", "lastExample": "Infrastructure debt fund placed in Q1 2026"},
        "revenue_impact": {"feesChf": "~CHF 18k annual on CHF 1.5M", "crossSell": "Anchor for future co-invest deal flow", "retentionLift": "Delivering exactly what she asked for deepens the relationship."},
        "personal_impact": {"angle": "Access & edge", "story": "Lina prizes access to scarce deals; bringing her an approved fund she asked for plays directly to that."},
        "compliance": {"mandateOk": True, "suitabilityOk": True, "cioApproved": True, "regulatoryFlags": ["Illiquidity disclosure to be acknowledged"]},
        "outreach": {
            "channel": "WhatsApp",
            "style": "Numbers-first",
            "subject": "The CHF private credit fund you wanted",
            "message": "Lina — the CHF-hedged private credit fund you asked about is open. Senior secured, ~6.5% target yield, quarterly liquidity. Suggest CHF 1.5M from cash + a small trim. Fits your alternatives target exactly. Want the one-pager?",
            "timing": "Anytime today — she replies fast",
            "timingReason": "Lina lives on WhatsApp and decides quickly on strong numbers.",
            "variants": [
                {"style": "Numbers-first", "label": "Terse pitch", "subject": "CHF private credit — open now",
                 "message": "Lina: CHF-hedged private credit fund open. ~6.5% target, senior secured, quarterly liquidity. CHF 1.5M from cash + small trim. One-pager?",
                 "bestFor": ["WhatsApp", "Phone"]},
                {"style": "Values-driven", "label": "Access framing", "subject": "The fund you asked for",
                 "message": "Lina, the CHF-hedged private credit fund you flagged in May is open and CIO-approved. It's the access-driven, uncorrelated sleeve you wanted. I'd start at CHF 1.5M. Shall I send terms?",
                 "bestFor": ["WhatsApp", "Email"]},
            ],
        },
        "sort_order": 3,
    },
    {
        "id": "r-tax-schneider",
        "client_id": "c-schneider",
        "ticker": None,
        "priority": "Low",
        "category": "Tax",
        "title": "Harvest losses on the gold ETF before year-end review",
        "advised": "Consider realising the small unrealised loss on the gold ETF to offset gains from the NVDA trim.",
        "trigger": "The proposed NVDA trim will book gains; the gold ETF sits on a modest unrealised loss that could offset them.",
        "why_client": "Eugen appreciates tidy, tax-aware stewardship and dislikes surprises at year-end.",
        "why_action": "Pairing the loss with the trim's gains is efficient and entirely in keeping with his careful style.",
        "impact": {"portfolioFit": 78, "riskDelta": "0.0", "expectedReturn": "tax-efficiency only", "sectorShift": "neutral"},
        "reason": {
            "storyline": "The gold ETF holds a small unrealised loss [1] that can offset gains from the planned NVDA trim [2].",
            "sources": [
                {"label": "Tax lot report", "outlet": "Internal", "excerpt": "Gold ETF: modest unrealised loss available.", "date": "20 Jun", "url": None},
                {"label": "Linked recommendation", "outlet": "AURA", "excerpt": "NVDA trim books realised gains.", "date": "20 Jun", "url": None},
            ],
        },
        "compliance": {"mandateOk": True, "suitabilityOk": True, "cioApproved": True, "regulatoryFlags": []},
        "outreach": {
            "channel": "Email",
            "style": "Values-driven",
            "subject": "A tidy tax point alongside the NVDA note",
            "message": "Dear Eugen,\n\nA small housekeeping thought to pair with the NVDA adjustment: we could realise the minor loss on the gold ETF to offset the gains from the trim. Purely tidy, no change to your overall positioning.\n\nWarm regards,\nSarah",
            "timing": "Bundle with the NVDA email",
            "timingReason": "He prefers consolidated, unhurried correspondence over multiple separate notes.",
        },
        "sort_order": 4,
    },
    {
        "id": "r-liquidity-raeber",
        "client_id": "c-raeber",
        "ticker": None,
        "priority": "Medium",
        "category": "Liquidity",
        "title": "Reduce idle cash into the cantonal green bond",
        "advised": "Move CHF 0.4M of the 22% cash buffer into the cantonal green bond to lift yield without changing risk.",
        "trigger": "Cash sits at 22% versus a 20% target while the green bond offers a clean, ESG-aligned yield pickup.",
        "why_client": "Anton wants ethical alignment and rigour; the cantonal green bond is exactly the kind of substantiated ESG instrument he respects.",
        "why_action": "It puts idle cash to work in a low-risk, methodology-transparent instrument he already holds and trusts.",
        "impact": {"portfolioFit": 83, "riskDelta": "0.0", "expectedReturn": "+0.2% portfolio yield", "sectorShift": "Cash 22% → 20%"},
        "reason": {
            "storyline": "Cash is 2pp above target [1]; the cantonal green bond offers a transparent, ESG-aligned yield he already holds [2].",
            "sources": [
                {"label": "Allocation drift report", "outlet": "Internal", "excerpt": "Cash 22% vs 20% target.", "date": "20 Jun", "url": None},
                {"label": "Green bond framework", "outlet": "Issuer", "excerpt": "Use-of-proceeds and impact reporting published.", "date": "01 Jun", "url": None},
            ],
        },
        "compliance": {"mandateOk": True, "suitabilityOk": True, "cioApproved": True, "regulatoryFlags": []},
        "outreach": {
            "channel": "In-Person",
            "style": "Values-driven",
            "subject": "A small idea for the next coffee",
            "message": "Dear Anton,\n\nWhen we next meet, I'd like to suggest moving a little of your cash into the cantonal green bond you already hold — same risk, a touch more yield, and the use-of-proceeds reporting is exactly the kind of rigour you value. I'll bring the framework documents.\n\nKind regards,\nSarah",
            "timing": "Next Basel coffee",
            "timingReason": "Anton prefers in-person meetings with documentation he can scrutinise.",
        },
        "sort_order": 5,
    },
]


# ===========================================================================
# MARKET EVENTS
# ===========================================================================
EVENTS = [
    {
        "id": "e-amazon",
        "kind": "Risk",
        "category": "Reputational",
        "title": "Amazon EU warehouse-labour investigation",
        "summary": "The European Commission opened a review into Amazon's warehouse working conditions. The CIO moved AMZN coverage to Sell across mandates pending clarity. Clients holding AMZN should be contacted in exposure order.",
        "date": "18 Jun",
        "severity": "High",
        "affected": [
            {"clientId": "c-huber", "ticker": "AMZN", "exposurePct": 6.2, "exposureChf": 0.79},
            {"clientId": "c-ammann", "ticker": "AMZN", "exposurePct": 5.5, "exposureChf": 2.27},
            {"clientId": "c-raeber", "ticker": "AMZN", "exposurePct": 4.1, "exposureChf": 0.35},
        ],
        "sort_order": 1,
    },
    {
        "id": "e-privatecredit",
        "kind": "Opportunity",
        "category": "Opportunity",
        "title": "New CIO-approved CHF-hedged private credit fund",
        "summary": "A senior-secured, CHF-hedged private credit fund opened for allocations with quarterly liquidity and a ~6.5% target yield. Best fit for clients with alternatives headroom and a yield appetite.",
        "date": "16 Jun",
        "severity": "Medium",
        "affected": [
            {"clientId": "c-ammann", "fitScore": 91, "fitReason": "Explicitly asked for this in May; has cash and alternatives headroom.", "suggestedAllocChf": 1.5},
            {"clientId": "c-schneider", "fitScore": 64, "fitReason": "Yield pickup suits the bond sleeve, but confirm his appetite for illiquidity.", "suggestedAllocChf": 0.8},
        ],
        "sort_order": 2,
    },
]


BOOK_METRIC = {"id": 1, "net_new_money": 6.4, "profitability": 0.82}


# ===========================================================================
# SEED RUNNER
# ===========================================================================
async def seed() -> None:
    await init_db()
    async with SessionLocal() as db:
        # Idempotent: clear in FK-safe order, then reinsert.
        await db.execute(delete(Recommendation))
        await db.execute(delete(MarketEvent))
        await db.execute(delete(Client))
        await db.execute(delete(BookMetric))
        await db.flush()

        db.add_all(Client(**c) for c in CLIENTS)
        db.add_all(Recommendation(**r) for r in RECOMMENDATIONS)
        db.add_all(MarketEvent(**e) for e in EVENTS)
        db.add(BookMetric(**BOOK_METRIC))

        await db.commit()

    print(
        f"Seeded {len(CLIENTS)} clients, {len(RECOMMENDATIONS)} recommendations, "
        f"{len(EVENTS)} events, and book metrics."
    )


if __name__ == "__main__":
    asyncio.run(seed())
