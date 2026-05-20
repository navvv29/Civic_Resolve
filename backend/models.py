"""
CivicResolve AI — Data Models
Structured schemas for complaints, AI decisions, and governance data.
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Optional
import json


@dataclass
class User:
    id: int = 0
    username: str = ""
    password_hash: str = ""
    role: str = "citizen"
    jurisdiction: str = ""
    full_name: str = ""
    created_at: str = ""

    def to_safe_dict(self):
        """Return dict without password hash."""
        d = asdict(self)
        del d['password_hash']
        return d


@dataclass
class Complaint:
    id: int = 0
    user_id: int = 0
    text: str = ""
    location: str = ""
    pii_data: str = ""
    category: str = ""
    sub_category: str = ""
    status: str = "submitted"
    priority: str = "medium"
    jurisdiction: str = ""
    assigned_to: Optional[int] = None
    created_at: str = ""
    updated_at: str = ""
    resolution_notes: str = ""

    def to_dict(self):
        return asdict(self)


@dataclass
class GovernanceInsight:
    """Structured output from the Gen-AI reasoning engine."""
    issue_summary: str = ""
    root_cause_analysis: str = ""
    affected_sectors: List[str] = field(default_factory=list)
    jurisdiction_mapping: str = ""
    recommended_actions: str = ""
    priority_level: str = "medium"
    risk_assessment: str = ""
    escalation_needed: bool = False
    confidence_score: float = 0.0
    explanation_trace: str = ""

    def to_dict(self):
        return asdict(self)

    def to_json(self):
        return json.dumps(self.to_dict(), indent=2)


@dataclass
class AuditEntry:
    id: int = 0
    user_id: int = 0
    username: str = ""
    action: str = ""
    target_type: str = ""
    target_id: str = ""
    details: str = ""
    timestamp: str = ""

    def to_dict(self):
        return asdict(self)


@dataclass
class KnowledgeEntry:
    id: int = 0
    sector: str = ""
    title: str = ""
    content: str = ""
    source: str = ""
    keywords: str = ""
    last_updated: str = ""

    def to_dict(self):
        return asdict(self)
