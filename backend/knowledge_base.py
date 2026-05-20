"""
CivicResolve AI — Knowledge Base (RAG-style)
Policy-aware governance knowledge repository for grounding AI recommendations.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def query_knowledge(sector, keywords=None):
    """Retrieve relevant governance knowledge for a sector.
    Simulates RAG retrieval for grounding AI outputs."""
    from backend.database import get_knowledge_by_sector

    entries = get_knowledge_by_sector(sector)
    if not entries:
        return []

    if keywords:
        # Rank by keyword overlap
        scored = []
        kw_set = set(k.lower() for k in keywords) if isinstance(keywords, list) else set(keywords.lower().split())
        for entry in entries:
            entry_kw = set(entry.get('keywords', '').lower().split(','))
            entry_kw = {k.strip() for k in entry_kw}
            overlap = len(kw_set & entry_kw)
            content_match = sum(1 for k in kw_set if k in entry.get('content', '').lower())
            scored.append((entry, overlap + content_match))
        scored.sort(key=lambda x: x[1], reverse=True)
        return [e for e, _ in scored if _ > 0] or entries[:2]

    return entries[:3]


def format_knowledge_context(entries):
    """Format knowledge entries as context string for AI reasoning."""
    if not entries:
        return "No specific governance policy data available for this sector."

    parts = []
    for entry in entries[:3]:
        parts.append(f"**{entry['title']}** ({entry['source']}): {entry['content']}")
    return " | ".join(parts)


def get_relevant_policies(sectors, complaint_text=""):
    """Get all relevant policies for a list of sectors."""
    all_policies = []
    seen_titles = set()
    keywords = complaint_text.lower().split() if complaint_text else None

    for sector in sectors:
        entries = query_knowledge(sector, keywords)
        for entry in entries:
            if entry['title'] not in seen_titles:
                seen_titles.add(entry['title'])
                all_policies.append(entry)

    return all_policies
