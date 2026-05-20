"""
CivicResolve AI — Predictive Risk Engine
Forecasts future risks if a complaint remains unsolved.
Uses rule-based cascading-impact modeling and reinforcement-style scoring
to generate a timeline of predicted consequences.
"""
import random
from datetime import datetime, timedelta

# ═══════════════════════════════════════════════════════════════
#  RISK CATEGORY DEFINITIONS
#  Each risk type has a base weight, description, and icon.
# ═══════════════════════════════════════════════════════════════

RISK_CATEGORIES = {
    "health_hazard": {
        "label": "Health Hazard",
        "icon": "🏥",
        "description": "Risk of disease outbreak or public health emergency",
    },
    "infrastructure_damage": {
        "label": "Infrastructure Damage",
        "icon": "🏗️",
        "description": "Progressive structural degradation and safety risk",
    },
    "economic_impact": {
        "label": "Economic Impact",
        "icon": "💰",
        "description": "Financial burden on citizens and local economy",
    },
    "social_unrest": {
        "label": "Social Unrest",
        "icon": "📢",
        "description": "Public dissatisfaction leading to protests or unrest",
    },
    "environmental_degradation": {
        "label": "Environmental Degradation",
        "icon": "🌍",
        "description": "Long-term environmental damage and ecosystem harm",
    },
    "safety_threat": {
        "label": "Public Safety Threat",
        "icon": "⚠️",
        "description": "Direct risk to life and safety of citizens",
    },
}


# ═══════════════════════════════════════════════════════════════
#  SECTOR → RISK MAPPING
#  Maps each governance sector to the risks it triggers
#  and the cascading chains when left unresolved.
# ═══════════════════════════════════════════════════════════════

SECTOR_RISK_PROFILES = {
    "Water & Sanitation": {
        "primary_risks": [
            {"risk": "health_hazard", "base_score": 0.8, "escalation_rate": 1.5},
            {"risk": "environmental_degradation", "base_score": 0.5, "escalation_rate": 1.2},
        ],
        "cascade_chain": [
            {"trigger": "health_hazard", "causes": "social_unrest", "delay_weeks": 2, "probability": 0.7},
            {"trigger": "health_hazard", "causes": "economic_impact", "delay_weeks": 3, "probability": 0.6},
        ],
        "severity_keywords": {
            "high": ["contamination", "sewage", "outbreak", "cholera", "dysentery", "flooding"],
            "medium": ["leak", "blockage", "overflow", "smell", "dirty"],
        },
    },
    "Roads & Infrastructure": {
        "primary_risks": [
            {"risk": "infrastructure_damage", "base_score": 0.7, "escalation_rate": 1.3},
            {"risk": "safety_threat", "base_score": 0.6, "escalation_rate": 1.4},
        ],
        "cascade_chain": [
            {"trigger": "safety_threat", "causes": "economic_impact", "delay_weeks": 1, "probability": 0.5},
            {"trigger": "infrastructure_damage", "causes": "economic_impact", "delay_weeks": 4, "probability": 0.8},
        ],
        "severity_keywords": {
            "high": ["collapse", "sinkhole", "bridge", "fatal", "accident"],
            "medium": ["pothole", "crack", "broken", "damaged"],
        },
    },
    "Electricity": {
        "primary_risks": [
            {"risk": "safety_threat", "base_score": 0.7, "escalation_rate": 1.6},
            {"risk": "economic_impact", "base_score": 0.5, "escalation_rate": 1.3},
        ],
        "cascade_chain": [
            {"trigger": "safety_threat", "causes": "social_unrest", "delay_weeks": 1, "probability": 0.6},
            {"trigger": "economic_impact", "causes": "social_unrest", "delay_weeks": 2, "probability": 0.5},
        ],
        "severity_keywords": {
            "high": ["electrocution", "fire", "explosion", "exposed wire", "transformer"],
            "medium": ["outage", "flickering", "low voltage", "blackout"],
        },
    },
    "Electricity & Lighting": {
        "primary_risks": [
            {"risk": "safety_threat", "base_score": 0.65, "escalation_rate": 1.5},
            {"risk": "economic_impact", "base_score": 0.4, "escalation_rate": 1.2},
        ],
        "cascade_chain": [
            {"trigger": "safety_threat", "causes": "social_unrest", "delay_weeks": 2, "probability": 0.5},
        ],
        "severity_keywords": {
            "high": ["electrocution", "fire", "exposed wire"],
            "medium": ["streetlight", "dark", "no light"],
        },
    },
    "Public Health": {
        "primary_risks": [
            {"risk": "health_hazard", "base_score": 0.9, "escalation_rate": 1.8},
            {"risk": "social_unrest", "base_score": 0.4, "escalation_rate": 1.2},
        ],
        "cascade_chain": [
            {"trigger": "health_hazard", "causes": "economic_impact", "delay_weeks": 2, "probability": 0.7},
            {"trigger": "health_hazard", "causes": "social_unrest", "delay_weeks": 3, "probability": 0.6},
        ],
        "severity_keywords": {
            "high": ["epidemic", "death", "hospital", "outbreak", "pandemic"],
            "medium": ["fever", "illness", "clinic", "medicine"],
        },
    },
    "Waste Management": {
        "primary_risks": [
            {"risk": "environmental_degradation", "base_score": 0.7, "escalation_rate": 1.3},
            {"risk": "health_hazard", "base_score": 0.6, "escalation_rate": 1.4},
        ],
        "cascade_chain": [
            {"trigger": "environmental_degradation", "causes": "health_hazard", "delay_weeks": 2, "probability": 0.7},
            {"trigger": "health_hazard", "causes": "social_unrest", "delay_weeks": 3, "probability": 0.5},
        ],
        "severity_keywords": {
            "high": ["toxic", "hazardous", "dumping", "chemical"],
            "medium": ["garbage", "overflowing", "stink", "rats"],
        },
    },
    "Transport": {
        "primary_risks": [
            {"risk": "safety_threat", "base_score": 0.5, "escalation_rate": 1.2},
            {"risk": "economic_impact", "base_score": 0.6, "escalation_rate": 1.3},
        ],
        "cascade_chain": [
            {"trigger": "economic_impact", "causes": "social_unrest", "delay_weeks": 3, "probability": 0.5},
        ],
        "severity_keywords": {
            "high": ["accident", "crash", "death", "overcrowded"],
            "medium": ["delay", "cancelled", "no service", "route"],
        },
    },
    "Environmental Issues": {
        "primary_risks": [
            {"risk": "environmental_degradation", "base_score": 0.85, "escalation_rate": 1.4},
            {"risk": "health_hazard", "base_score": 0.5, "escalation_rate": 1.3},
        ],
        "cascade_chain": [
            {"trigger": "environmental_degradation", "causes": "health_hazard", "delay_weeks": 4, "probability": 0.6},
            {"trigger": "environmental_degradation", "causes": "economic_impact", "delay_weeks": 6, "probability": 0.5},
        ],
        "severity_keywords": {
            "high": ["toxic", "pollution", "deforestation", "oil spill"],
            "medium": ["noise", "dust", "emission", "smoke"],
        },
    },
    "Social Welfare Delivery": {
        "primary_risks": [
            {"risk": "social_unrest", "base_score": 0.7, "escalation_rate": 1.5},
            {"risk": "economic_impact", "base_score": 0.6, "escalation_rate": 1.3},
        ],
        "cascade_chain": [
            {"trigger": "social_unrest", "causes": "health_hazard", "delay_weeks": 4, "probability": 0.4},
        ],
        "severity_keywords": {
            "high": ["starvation", "denied", "corruption", "no pension"],
            "medium": ["delay", "pending", "not received", "wrong amount"],
        },
    },
    "Disaster Response": {
        "primary_risks": [
            {"risk": "safety_threat", "base_score": 0.95, "escalation_rate": 2.0},
            {"risk": "health_hazard", "base_score": 0.8, "escalation_rate": 1.8},
            {"risk": "infrastructure_damage", "base_score": 0.7, "escalation_rate": 1.5},
        ],
        "cascade_chain": [
            {"trigger": "safety_threat", "causes": "health_hazard", "delay_weeks": 1, "probability": 0.9},
            {"trigger": "health_hazard", "causes": "social_unrest", "delay_weeks": 1, "probability": 0.8},
            {"trigger": "infrastructure_damage", "causes": "economic_impact", "delay_weeks": 2, "probability": 0.9},
        ],
        "severity_keywords": {
            "high": ["flood", "earthquake", "cyclone", "landslide", "fire", "tsunami"],
            "medium": ["heavy rain", "storm", "waterlogging"],
        },
    },
    "Education & Welfare": {
        "primary_risks": [
            {"risk": "social_unrest", "base_score": 0.5, "escalation_rate": 1.2},
            {"risk": "economic_impact", "base_score": 0.4, "escalation_rate": 1.1},
        ],
        "cascade_chain": [
            {"trigger": "social_unrest", "causes": "economic_impact", "delay_weeks": 4, "probability": 0.4},
        ],
        "severity_keywords": {
            "high": ["abuse", "no teacher", "building collapse", "child labour"],
            "medium": ["no books", "broken", "closed", "shortage"],
        },
    },
    "Public Safety": {
        "primary_risks": [
            {"risk": "safety_threat", "base_score": 0.8, "escalation_rate": 1.6},
            {"risk": "social_unrest", "base_score": 0.5, "escalation_rate": 1.3},
        ],
        "cascade_chain": [
            {"trigger": "safety_threat", "causes": "social_unrest", "delay_weeks": 1, "probability": 0.7},
            {"trigger": "social_unrest", "causes": "economic_impact", "delay_weeks": 3, "probability": 0.5},
        ],
        "severity_keywords": {
            "high": ["murder", "attack", "gang", "robbery", "assault"],
            "medium": ["theft", "stray dogs", "harassment", "noise"],
        },
    },
    "Roads & Transport": {
        "primary_risks": [
            {"risk": "infrastructure_damage", "base_score": 0.65, "escalation_rate": 1.3},
            {"risk": "safety_threat", "base_score": 0.55, "escalation_rate": 1.3},
        ],
        "cascade_chain": [
            {"trigger": "safety_threat", "causes": "economic_impact", "delay_weeks": 2, "probability": 0.6},
        ],
        "severity_keywords": {
            "high": ["collapse", "fatal", "accident"],
            "medium": ["pothole", "no signal", "broken road"],
        },
    },
}

# Fallback profile for unmapped sectors
_FALLBACK_PROFILE = {
    "primary_risks": [
        {"risk": "social_unrest", "base_score": 0.4, "escalation_rate": 1.1},
        {"risk": "economic_impact", "base_score": 0.3, "escalation_rate": 1.1},
    ],
    "cascade_chain": [],
    "severity_keywords": {"high": [], "medium": []},
}


# ═══════════════════════════════════════════════════════════════
#  PRIORITY → MULTIPLIER
# ═══════════════════════════════════════════════════════════════

PRIORITY_MULTIPLIERS = {
    "emergency": 2.0,
    "critical": 1.6,
    "high": 1.3,
    "medium": 1.0,
    "low": 0.7,
}


# ═══════════════════════════════════════════════════════════════
#  TIMELINE INTERVALS
# ═══════════════════════════════════════════════════════════════

TIMELINE_INTERVALS = [
    {"label": "1 Week", "weeks": 1, "icon": "📅"},
    {"label": "2 Weeks", "weeks": 2, "icon": "📆"},
    {"label": "1 Month", "weeks": 4, "icon": "🗓️"},
    {"label": "3 Months", "weeks": 12, "icon": "📊"},
    {"label": "6 Months", "weeks": 26, "icon": "⚡"},
]


def predict_future_risks(complaint: dict) -> dict:
    """
    Generate future risk predictions for a complaint.

    Returns a structured prediction with:
    - Risk scores per category
    - Timeline of escalation at defined intervals
    - Cascading impact chain
    - Overall risk level
    - Actionable warnings
    """
    category = complaint.get("category", "General Administration")
    priority = complaint.get("priority", "medium")
    status = complaint.get("status", "submitted")
    text = complaint.get("text", "")
    complaint_id = complaint.get("id", 0)
    created_at = complaint.get("created_at", "")

    # Already resolved? Minimal risk.
    if status in ("resolved", "closed"):
        return _resolved_prediction(complaint_id, category)

    # Get risk profile for the sector
    profile = SECTOR_RISK_PROFILES.get(category, _FALLBACK_PROFILE)

    # Compute time elapsed
    elapsed_weeks = _compute_elapsed_weeks(created_at)

    # Priority multiplier
    p_mult = PRIORITY_MULTIPLIERS.get(priority, 1.0)

    # Text severity boost
    text_boost = _compute_text_severity(text, profile.get("severity_keywords", {}))

    # ── Compute current risk scores ──
    risk_scores = {}
    for risk_entry in profile["primary_risks"]:
        risk_id = risk_entry["risk"]
        base = risk_entry["base_score"]
        rate = risk_entry["escalation_rate"]

        # Score grows with time: base * (rate ^ elapsed_weeks) * priority * text_boost
        current_score = min(1.0, base * (rate ** min(elapsed_weeks, 12)) * p_mult * text_boost)
        risk_scores[risk_id] = {
            "score": round(current_score, 3),
            "label": RISK_CATEGORIES[risk_id]["label"],
            "icon": RISK_CATEGORIES[risk_id]["icon"],
            "description": RISK_CATEGORIES[risk_id]["description"],
            "severity": _score_to_severity(current_score),
        }

    # ── Add cascading risks ──
    cascade_events = []
    for chain in profile.get("cascade_chain", []):
        trigger_id = chain["trigger"]
        caused_id = chain["causes"]
        trigger_score = risk_scores.get(trigger_id, {}).get("score", 0)

        if trigger_score > 0.3:
            cascade_score = min(1.0, trigger_score * chain["probability"] * p_mult)
            cascade_events.append({
                "trigger": RISK_CATEGORIES.get(trigger_id, {}).get("label", trigger_id),
                "trigger_icon": RISK_CATEGORIES.get(trigger_id, {}).get("icon", ""),
                "causes": RISK_CATEGORIES.get(caused_id, {}).get("label", caused_id),
                "causes_icon": RISK_CATEGORIES.get(caused_id, {}).get("icon", ""),
                "delay_weeks": chain["delay_weeks"],
                "probability": round(chain["probability"] * 100),
                "projected_score": round(cascade_score, 3),
                "severity": _score_to_severity(cascade_score),
            })

            # Add the cascaded risk to scores if not already present
            if caused_id not in risk_scores or risk_scores[caused_id]["score"] < cascade_score:
                risk_scores[caused_id] = {
                    "score": round(cascade_score, 3),
                    "label": RISK_CATEGORIES[caused_id]["label"],
                    "icon": RISK_CATEGORIES[caused_id]["icon"],
                    "description": RISK_CATEGORIES[caused_id]["description"],
                    "severity": _score_to_severity(cascade_score),
                    "is_cascade": True,
                }

    # ── Build timeline ──
    timeline = _build_risk_timeline(profile, p_mult, text_boost, elapsed_weeks)

    # ── Overall risk level ──
    max_score = max((r["score"] for r in risk_scores.values()), default=0)
    overall_level = _score_to_severity(max_score)

    # ── Actionable warnings ──
    warnings = _generate_warnings(risk_scores, cascade_events, priority, elapsed_weeks)

    return {
        "complaint_id": complaint_id,
        "category": category,
        "priority": priority,
        "elapsed_weeks": round(elapsed_weeks, 1),
        "risk_scores": risk_scores,
        "cascade_events": cascade_events,
        "timeline": timeline,
        "overall_risk_level": overall_level,
        "overall_risk_score": round(max_score, 3),
        "warnings": warnings,
        "prediction_generated_at": datetime.utcnow().isoformat(),
    }


# ═══════════════════════════════════════════════════════════════
#  INTERNAL HELPERS
# ═══════════════════════════════════════════════════════════════

def _resolved_prediction(complaint_id, category):
    """Return a minimal prediction for already-resolved complaints."""
    return {
        "complaint_id": complaint_id,
        "category": category,
        "priority": "resolved",
        "elapsed_weeks": 0,
        "risk_scores": {},
        "cascade_events": [],
        "timeline": [],
        "overall_risk_level": "none",
        "overall_risk_score": 0,
        "warnings": ["✅ This complaint has been resolved. No active risks."],
        "prediction_generated_at": datetime.utcnow().isoformat(),
    }


def _compute_elapsed_weeks(created_at: str) -> float:
    """Calculate weeks elapsed since complaint creation."""
    if not created_at:
        return 0
    try:
        created = datetime.fromisoformat(created_at.replace("Z", "+00:00").replace(" ", "T"))
        now = datetime.utcnow()
        if created.tzinfo:
            from datetime import timezone
            now = now.replace(tzinfo=timezone.utc)
        delta = now - created
        return max(0, delta.total_seconds() / (7 * 24 * 3600))
    except (ValueError, TypeError):
        return 0


def _compute_text_severity(text: str, keywords: dict) -> float:
    """Boost risk score based on severe keywords in complaint text."""
    if not text:
        return 1.0
    text_lower = text.lower()
    for kw in keywords.get("high", []):
        if kw in text_lower:
            return 1.4
    for kw in keywords.get("medium", []):
        if kw in text_lower:
            return 1.15
    return 1.0


def _score_to_severity(score: float) -> str:
    """Convert a 0-1 risk score to a severity label."""
    if score >= 0.8:
        return "critical"
    elif score >= 0.6:
        return "high"
    elif score >= 0.35:
        return "medium"
    elif score > 0.1:
        return "low"
    return "none"


def _build_risk_timeline(profile: dict, p_mult: float, text_boost: float, current_weeks: float) -> list:
    """Build a timeline showing risk escalation at future intervals."""
    timeline = []
    for interval in TIMELINE_INTERVALS:
        future_week = current_weeks + interval["weeks"]
        interval_risks = {}

        for risk_entry in profile["primary_risks"]:
            risk_id = risk_entry["risk"]
            base = risk_entry["base_score"]
            rate = risk_entry["escalation_rate"]
            score = min(1.0, base * (rate ** min(future_week, 16)) * p_mult * text_boost)
            interval_risks[risk_id] = {
                "score": round(score, 3),
                "label": RISK_CATEGORIES[risk_id]["label"],
                "icon": RISK_CATEGORIES[risk_id]["icon"],
                "severity": _score_to_severity(score),
            }

        max_future = max((r["score"] for r in interval_risks.values()), default=0)
        timeline.append({
            "label": interval["label"],
            "icon": interval["icon"],
            "weeks_from_now": interval["weeks"],
            "risks": interval_risks,
            "overall_score": round(max_future, 3),
            "overall_severity": _score_to_severity(max_future),
        })

    return timeline


def _generate_warnings(risk_scores: dict, cascade_events: list, priority: str, elapsed_weeks: float) -> list:
    """Generate actionable warning messages."""
    warnings = []

    # Critical risk warnings
    for rid, rdata in risk_scores.items():
        if rdata["severity"] == "critical":
            warnings.append(
                f"🚨 CRITICAL: {rdata['icon']} {rdata['label']} risk is at {int(rdata['score'] * 100)}%. "
                f"Immediate intervention required."
            )
        elif rdata["severity"] == "high":
            warnings.append(
                f"⚠️ HIGH RISK: {rdata['icon']} {rdata['label']} score is {int(rdata['score'] * 100)}%. "
                f"Urgent action recommended within 48 hours."
            )

    # Cascade warnings
    for ce in cascade_events:
        if ce["projected_score"] > 0.5:
            warnings.append(
                f"🔗 CASCADE ALERT: Unresolved {ce['trigger']} is projected to trigger "
                f"{ce['causes']} within {ce['delay_weeks']} week(s) ({ce['probability']}% probability)."
            )

    # Time-based warnings
    if elapsed_weeks > 4 and priority in ("critical", "emergency"):
        warnings.append(
            f"⏰ OVERDUE: This {priority}-priority complaint has been unresolved for "
            f"{int(elapsed_weeks)} weeks. Escalation is strongly recommended."
        )
    elif elapsed_weeks > 2:
        warnings.append(
            f"⏳ This complaint has been pending for {int(elapsed_weeks)} weeks. "
            f"Risk levels are increasing over time."
        )

    if not warnings:
        warnings.append("📋 Risks are currently within acceptable limits. Monitor and resolve promptly.")

    return warnings
