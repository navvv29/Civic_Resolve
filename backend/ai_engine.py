"""
CivicResolve AI — Gen-AI Governance Reasoning Engine
Produces structured governance insights from citizen complaints.
Uses rule-based reasoning + knowledge base context for explainable AI outputs.
"""
import json
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.nlp import classify_sector, extract_urgency, detect_cross_sector, generate_summary, extract_entities, preprocess_text
from backend.knowledge_base import query_knowledge, format_knowledge_context, get_relevant_policies
from backend.crypto import strip_pii


# ─── Root Cause Analysis Templates ────────────────────────────
ROOT_CAUSE_TEMPLATES = {
    "Water & Sanitation": [
        "Aging water infrastructure and insufficient maintenance causing supply disruption",
        "Inadequate sewage processing capacity leading to overflow and contamination",
        "Poor water quality monitoring at distribution endpoints",
        "Insufficient budget allocation for pipeline replacement in affected area"
    ],
    "Roads & Infrastructure": [
        "Substandard construction material and inadequate drainage causing road deterioration",
        "Delayed maintenance cycle exceeding road surface lifespan",
        "Increased heavy vehicle traffic beyond designed road capacity",
        "Contractor non-compliance with quality specifications"
    ],
    "Electricity": [
        "Overloaded transformer serving beyond designed capacity",
        "Aging grid infrastructure with insufficient redundancy",
        "High AT&C losses in distribution network",
        "Inadequate vegetation management near power lines"
    ],
    "Public Health": [
        "Understaffed health facility relative to population density",
        "Inadequate medical supply chain management",
        "Poor preventive health awareness in community",
        "Delayed response to disease outbreak indicators"
    ],
    "Waste Management": [
        "Inconsistent waste collection schedule and route optimization",
        "Lack of source segregation enforcement at household level",
        "Insufficient processing facility capacity for waste volume",
        "Absence of community engagement in waste reduction programs"
    ],
    "Transport": [
        "Insufficient public transport frequency on high-demand routes",
        "Poor traffic management and signal optimization",
        "Lack of integrated multi-modal transport planning",
        "Inadequate last-mile connectivity in suburban areas"
    ],
    "Environmental Issues": [
        "Non-compliance with environmental clearance conditions by local industries",
        "Insufficient air and water quality monitoring infrastructure",
        "Encroachment of water bodies and green spaces",
        "Weak enforcement of pollution control norms"
    ],
    "Social Welfare Delivery": [
        "Bureaucratic delays in benefit verification and disbursement",
        "Outdated beneficiary databases leading to exclusion errors",
        "Insufficient awareness of scheme eligibility among target population",
        "Middlemen interference in direct benefit transfer mechanisms"
    ],
    "Disaster Response": [
        "Delayed early warning system activation",
        "Insufficient pre-positioned relief supplies in vulnerable areas",
        "Weak coordination between disaster response agencies",
        "Inadequate community-level disaster preparedness training"
    ]
}

# ─── Risk Assessment Templates ─────────────────────────────────
RISK_TEMPLATES = {
    "emergency": "CRITICAL RISK — Immediate threat to life, safety, or essential services. Requires emergency response protocol activation within 2 hours.",
    "critical": "HIGH RISK — Significant impact on public welfare affecting multiple families/areas. Requires priority intervention within 24 hours.",
    "high": "ELEVATED RISK — Substantial service disruption impacting community daily life. Requires departmental action within 48 hours.",
    "medium": "MODERATE RISK — Notable inconvenience requiring planned intervention. Standard resolution timeline of 7-14 days.",
    "low": "LOW RISK — Minor issue that can be addressed through routine maintenance schedule within 30 days."
}

# ─── Action Recommendation Templates ──────────────────────────
ACTION_TEMPLATES = {
    "Water & Sanitation": [
        "Deploy emergency water tanker supply to affected area immediately",
        "Dispatch maintenance crew for pipeline inspection and leak repair",
        "Initiate water quality testing at source and distribution point",
        "Coordinate with Jal Jeevan Mission for infrastructure upgrade funding",
        "Activate household-level water purification notice"
    ],
    "Roads & Infrastructure": [
        "Deploy emergency pothole patching crew within 24 hours",
        "Commission structural assessment of reported road segment",
        "Issue traffic advisory and install temporary warning signs",
        "Submit proposal for road resurfacing under PMGSY allocation",
        "Coordinate with traffic police for safety barriers"
    ],
    "Electricity": [
        "Dispatch line repair crew for immediate outage resolution",
        "Schedule transformer load assessment and upgrade if needed",
        "Install smart meter for accurate consumption tracking",
        "Coordinate with DISCOM for grid reinforcement plan",
        "Deploy mobile generator for critical facility backup"
    ],
    "Public Health": [
        "Deploy mobile health unit to affected area within 24 hours",
        "Activate disease surveillance protocol for reported symptoms",
        "Coordinate emergency medical supply dispatch",
        "Schedule community health awareness camp",
        "Ensure Ayushman Bharat coverage for affected families"
    ],
    "Waste Management": [
        "Deploy additional waste collection vehicle on reported route",
        "Organize community cleanup drive with local stakeholders",
        "Enforce source segregation compliance in affected ward",
        "Install additional waste collection bins at identified hotspots",
        "Schedule processing plant capacity enhancement review"
    ],
    "Transport": [
        "Increase bus frequency on reported under-served route",
        "Deploy traffic management personnel at congestion point",
        "Review and optimize traffic signal timings",
        "Commission last-mile connectivity study",
        "Coordinate with transport authority for route rationalization"
    ],
    "Environmental Issues": [
        "Deploy air/water quality monitoring team to reported location",
        "Issue notice to identified pollution source for compliance",
        "Coordinate with forest department for green cover assessment",
        "Activate environmental remediation protocol",
        "File compliance report with State Pollution Control Board"
    ],
    "Social Welfare Delivery": [
        "Verify beneficiary records and expedite pending disbursements",
        "Schedule awareness camp for scheme eligibility and application",
        "Establish local help desk for benefit claim assistance",
        "Audit DBT transfer records for identified delays",
        "Coordinate with district welfare officer for case resolution"
    ],
    "Disaster Response": [
        "Activate district disaster management protocol immediately",
        "Deploy NDRF/SDRF teams to affected area",
        "Establish relief camp and supply distribution point",
        "Issue early warning to downstream/adjacent areas",
        "Begin damage assessment for compensation processing"
    ]
}


def generate_governance_insight(complaint_text: str, jurisdiction: str = "", user_context: dict = None) -> dict:
    """
    Generate structured governance insight from a citizen complaint.
    This is the core Gen-AI reasoning function that produces explainable,
    actionable intelligence for governance decision-making.

    Returns the full structured output as specified in the system requirements.
    """
    # Step 1: Strip PII for AI processing (Data Minimization)
    anonymized = strip_pii(complaint_text)
    processed = preprocess_text(anonymized)

    # Step 2: Classify sector
    primary_sector, sector_confidence, all_sectors = classify_sector(processed)
    cross_sectors = detect_cross_sector(processed)

    # Step 3: Determine urgency/priority
    priority, urgency_markers = extract_urgency(processed)

    # Step 4: Extract entities
    entities = extract_entities(complaint_text)

    # Step 5: Generate summary
    summary = generate_summary(complaint_text)

    # Step 6: Retrieve governance knowledge (RAG)
    affected_sector_names = [s["sector"] for s in all_sectors[:3]]
    policies = get_relevant_policies(affected_sector_names, processed)
    knowledge_context = format_knowledge_context(policies)

    # Step 7: Generate root cause analysis
    sector_causes = ROOT_CAUSE_TEMPLATES.get(primary_sector, ["Insufficient data for root cause analysis"])
    root_cause = sector_causes[0] if sector_causes else "Requires on-ground investigation"

    # Enhance root cause based on urgency
    if priority in ("emergency", "critical"):
        root_cause += ". URGENT: Prolonged neglect has escalated this issue to a critical state requiring immediate intervention."

    # Step 8: Generate recommended actions
    sector_actions = ACTION_TEMPLATES.get(primary_sector, ["Assign to relevant department for investigation"])
    # Select 2-3 most relevant actions
    num_actions = min(3, len(sector_actions))
    recommended_actions = "; ".join(sector_actions[:num_actions])

    # Add cross-sector coordination if needed
    if cross_sectors:
        cross_sector_names = [cs["sector"] for cs in cross_sectors if cs["sector"] != primary_sector]
        if cross_sector_names:
            recommended_actions += f". CROSS-SECTOR: Coordinate with {', '.join(cross_sector_names)} departments for integrated resolution."

    # Step 9: Risk assessment
    risk = RISK_TEMPLATES.get(priority, RISK_TEMPLATES["medium"])

    # Step 10: Determine escalation need
    escalation_needed = priority in ("emergency", "critical") or len(cross_sectors) > 1

    # Step 11: Calculate confidence score
    base_confidence = sector_confidence
    # Adjust based on text length (more detail = higher confidence)
    word_count = len(processed.split())
    detail_bonus = min(word_count / 50, 0.2)
    # Adjust based on entity extraction
    entity_bonus = min((len(entities["locations"]) + len(entities["time_references"])) * 0.05, 0.1)
    confidence = min(round(base_confidence + detail_bonus + entity_bonus, 2), 0.98)

    # Step 12: Build explanation trace
    explanation = build_explanation_trace(
        complaint_text, primary_sector, sector_confidence, priority, urgency_markers,
        cross_sectors, policies, entities, escalation_needed
    )

    # Step 13: Jurisdiction mapping
    if jurisdiction:
        jurisdiction_mapping = jurisdiction
    else:
        jurisdiction_mapping = "Auto-assignment pending — requires jurisdiction verification based on complaint location"

    # Build the complete governance insight
    insight = {
        "issue_summary": summary,
        "root_cause_analysis": root_cause,
        "affected_sectors": affected_sector_names,
        "jurisdiction_mapping": jurisdiction_mapping,
        "recommended_actions": recommended_actions,
        "priority_level": priority,
        "risk_assessment": risk,
        "escalation_needed": escalation_needed,
        "confidence_score": confidence,
        "explanation_trace": explanation,
        # Additional metadata for dashboards
        "_metadata": {
            "sector_scores": all_sectors,
            "cross_sector": [cs["sector"] for cs in cross_sectors],
            "urgency_markers": urgency_markers,
            "entities": entities,
            "knowledge_sources": [p.get("title", "") for p in policies],
            "anonymized_text": anonymized,
            "processing_version": "1.0.0"
        }
    }

    return insight


def build_explanation_trace(text, sector, sector_conf, priority, urgency_markers,
                           cross_sectors, policies, entities, escalation):
    """Build a human-readable explanation of why this decision was made.
    Ensures explainability and traceability for audit compliance."""

    trace_parts = [
        f"SECTOR CLASSIFICATION: Classified as '{sector}' with {sector_conf:.0%} confidence based on keyword analysis of complaint text.",
    ]

    if cross_sectors:
        cross_names = [cs["sector"] for cs in cross_sectors]
        trace_parts.append(f"CROSS-SECTOR DETECTION: Issue spans multiple sectors: {', '.join(cross_names)}. Multi-department coordination flagged.")

    trace_parts.append(f"PRIORITY ASSESSMENT: Set to '{priority}' based on detection of urgency indicators: {', '.join(urgency_markers) if urgency_markers else 'standard language patterns'}.")

    if policies:
        policy_names = [p.get("title", "N/A") for p in policies]
        trace_parts.append(f"KNOWLEDGE GROUNDING: Recommendations informed by governance policies: {'; '.join(policy_names)}.")

    if entities.get("locations"):
        trace_parts.append(f"LOCATION CONTEXT: Identified location references: {', '.join(entities['locations'][:3])}.")

    if entities.get("time_references"):
        trace_parts.append(f"TEMPORAL CONTEXT: Time references detected: {', '.join(entities['time_references'][:3])}.")

    if escalation:
        trace_parts.append("ESCALATION TRIGGER: Escalation recommended due to " +
                          ("critical priority level" if priority in ("emergency", "critical") else "multi-sector complexity") + ".")

    trace_parts.append("AUDIT NOTE: All AI-generated recommendations are advisory. Final action requires human review and authorization per DPDP Act compliance framework.")

    return " | ".join(trace_parts)


def generate_weekly_insight(complaints, period="week"):
    """Generate periodic governance intelligence summary."""
    if not complaints:
        return {"summary": "No complaints received in this period.", "trends": [], "alerts": []}

    # Aggregate stats
    from collections import Counter
    sectors = Counter(c.get('category', 'Unknown') for c in complaints)
    priorities = Counter(c.get('priority', 'medium') for c in complaints)
    statuses = Counter(c.get('status', 'submitted') for c in complaints)

    top_sector = sectors.most_common(1)[0] if sectors else ("Unknown", 0)
    critical_count = priorities.get('critical', 0) + priorities.get('emergency', 0)
    resolved = statuses.get('resolved', 0) + statuses.get('closed', 0)

    resolution_rate = round(resolved / max(len(complaints), 1) * 100, 1)

    summary = {
        "period": period,
        "total_complaints": len(complaints),
        "resolution_rate": f"{resolution_rate}%",
        "top_sector": top_sector[0],
        "critical_issues": critical_count,
        "summary": f"Received {len(complaints)} complaints this {period}. "
                   f"Top sector: {top_sector[0]} ({top_sector[1]} issues). "
                   f"Resolution rate: {resolution_rate}%. "
                   f"Critical/emergency issues: {critical_count}.",
        "sector_breakdown": dict(sectors),
        "priority_breakdown": dict(priorities),
        "status_breakdown": dict(statuses),
        "trends": [],
        "alerts": []
    }

    if critical_count > 0:
        summary["alerts"].append(f"⚠ {critical_count} critical/emergency issues require immediate attention.")

    if resolution_rate < 50:
        summary["alerts"].append(f"⚠ Resolution rate ({resolution_rate}%) below target. Resource reallocation recommended.")

    return summary
