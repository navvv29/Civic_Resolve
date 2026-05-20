"""
CivicResolve AI — Fraud Detection Engine
Rule-based fraud scoring for citizen complaints.
Detects rapid-fire submissions, text similarity abuse, template patterns, and urgency inflation.
"""
import re
import math
from collections import Counter, defaultdict
from backend.clustering import compute_tfidf, cosine_similarity, tokenize


# ─── Fraud Indicators ─────────────────────────────────────────

TEMPLATE_PHRASES = [
    "i want to complain", "please look into this", "kindly resolve",
    "this is to inform you", "dear sir", "respected sir", "to whom it may concern",
    "i am writing to", "please take action", "i hereby", "urgent matter",
    "as per my previous", "look into this matter", "take necessary action"
]

SPAM_PATTERNS = [
    r'(.{10,})\1{2,}',           # Repeated text blocks
    r'[A-Z]{20,}',               # Excessive caps
    r'[!]{5,}',                   # Excessive exclamation marks
    r'(.)\1{8,}',                 # Repeated characters (aaaaaaa)
]


def detect_rapid_fire(complaints, user_id, window_minutes=30, threshold=3):
    """Detect if a user submitted too many complaints in a short window."""
    from datetime import datetime, timedelta

    user_complaints = [c for c in complaints if c.get('user_id') == user_id]
    if len(user_complaints) < threshold:
        return {"flagged": False, "count": len(user_complaints), "score": 0.0}

    # Sort by creation time
    sorted_c = sorted(user_complaints, key=lambda x: x.get('created_at', ''))

    # Parse timestamps safely
    def parse_ts(ts_str):
        try:
            return datetime.fromisoformat(ts_str)
        except (ValueError, TypeError):
            return None

    # Check windowed bursts using actual timestamp comparison
    max_burst = 1
    for i in range(len(sorted_c)):
        t_start = parse_ts(sorted_c[i].get('created_at', ''))
        if not t_start:
            continue
        burst = 1
        for j in range(i + 1, len(sorted_c)):
            t_end = parse_ts(sorted_c[j].get('created_at', ''))
            if not t_end:
                continue
            # Only count if within the time window
            if (t_end - t_start) <= timedelta(minutes=window_minutes):
                burst += 1
            else:
                break  # sorted list, so no later entry will be within window either
        max_burst = max(max_burst, burst)

    score = min(max_burst / threshold, 1.0) if max_burst >= threshold else 0.0
    return {
        "flagged": max_burst >= threshold,
        "count": len(user_complaints),
        "burst": max_burst,
        "score": round(score, 2)
    }


def detect_template_language(text):
    """Detect overly generic or template-like complaint language."""
    text_lower = text.lower().strip()
    matched = []

    for phrase in TEMPLATE_PHRASES:
        if phrase in text_lower:
            matched.append(phrase)

    # Check for very short, generic text
    word_count = len(text_lower.split())
    is_too_short = word_count < 8

    # Check for spam patterns
    spam_hits = []
    for pattern in SPAM_PATTERNS:
        if re.search(pattern, text):
            spam_hits.append(pattern)

    template_score = min(len(matched) * 0.2, 0.6)
    spam_score = min(len(spam_hits) * 0.3, 0.6)
    short_score = 0.3 if is_too_short else 0.0

    total_score = min(template_score + spam_score + short_score, 1.0)

    return {
        "flagged": total_score > 0.3,
        "template_phrases": matched,
        "spam_patterns": len(spam_hits),
        "word_count": word_count,
        "score": round(total_score, 2)
    }


def detect_urgency_inflation(text, ai_priority=None):
    """Detect if urgency language is disproportionate to actual content."""
    text_lower = text.lower()

    # Count urgency words
    urgency_words = ["emergency", "urgent", "immediately", "dying", "death",
                     "critical", "danger", "sos", "life threatening", "collapse",
                     "fire", "rescue", "help help", "please help"]

    matched_urgency = [w for w in urgency_words if w in text_lower]

    # Count substance words (specific details)
    substance_words = tokenize(text_lower)
    substance_count = len(substance_words)

    # High urgency + low substance = potential inflation
    urgency_ratio = len(matched_urgency) / max(substance_count, 1)

    inflated = urgency_ratio > 0.15 and len(matched_urgency) >= 2 and substance_count < 20
    score = min(urgency_ratio * 3, 1.0) if inflated else 0.0

    return {
        "flagged": inflated,
        "urgency_words": matched_urgency,
        "substance_word_count": substance_count,
        "urgency_ratio": round(urgency_ratio, 3),
        "score": round(score, 2)
    }


def detect_text_similarity_abuse(complaints, target_idx, threshold=0.80):
    """Detect if a complaint is near-identical to others (copy-paste abuse)."""
    if len(complaints) < 2:
        return {"flagged": False, "similar_ids": [], "score": 0.0}

    texts = [c.get('anonymized_text', c.get('text', '')) for c in complaints]
    vectors, vocab = compute_tfidf(texts)

    if not vectors or target_idx >= len(vectors):
        return {"flagged": False, "similar_ids": [], "score": 0.0}

    similar = []
    target_vec = vectors[target_idx]
    target_user = complaints[target_idx].get('user_id')

    for j in range(len(complaints)):
        if j == target_idx:
            continue
        sim = cosine_similarity(target_vec, vectors[j])
        if sim >= threshold:
            similar.append({
                "id": complaints[j].get('id'),
                "similarity": round(sim, 3),
                "same_user": complaints[j].get('user_id') == target_user
            })

    max_sim = max([s["similarity"] for s in similar], default=0)
    same_user_dupes = [s for s in similar if s["same_user"]]

    # Higher score if same user is submitting near-identical complaints
    score = max_sim if same_user_dupes else max_sim * 0.5

    return {
        "flagged": len(similar) > 0,
        "similar_ids": similar,
        "max_similarity": max_sim,
        "same_user_duplicates": len(same_user_dupes),
        "score": round(min(score, 1.0), 2)
    }


def generate_fraud_report(complaints):
    """
    Generate a comprehensive fraud report for all complaints.
    Returns a list of complaint fraud assessments sorted by risk.
    """
    if not complaints:
        return {"flagged_complaints": [], "summary": {"total": 0, "flagged": 0, "high_risk": 0}}

    # Pre-compute TF-IDF for similarity checks
    texts = [c.get('anonymized_text', c.get('text', '')) for c in complaints]
    vectors, vocab = compute_tfidf(texts)

    results = []
    all_assessments = []

    for i, complaint in enumerate(complaints):
        text = complaint.get('text', complaint.get('anonymized_text', ''))
        user_id = complaint.get('user_id')

        # Run all fraud checks
        rapid = detect_rapid_fire(complaints, user_id)
        template = detect_template_language(text)
        inflation = detect_urgency_inflation(text, complaint.get('priority'))

        # Similarity abuse (use pre-computed vectors)
        sim_similar = []
        if vectors and i < len(vectors):
            for j in range(len(complaints)):
                if j == i:
                    continue
                sim = cosine_similarity(vectors[i], vectors[j])
                if sim >= 0.80:
                    sim_similar.append({
                        "id": complaints[j].get('id'),
                        "similarity": round(sim, 3),
                        "same_user": complaints[j].get('user_id') == user_id
                    })

        same_user_dupes = [s for s in sim_similar if s["same_user"]]
        sim_score = max([s["similarity"] for s in sim_similar], default=0)
        similarity_result = {
            "flagged": len(sim_similar) > 0,
            "similar_ids": sim_similar,
            "same_user_duplicates": len(same_user_dupes),
            "score": round(min(sim_score if same_user_dupes else sim_score * 0.5, 1.0), 2)
        }

        # Composite fraud score (weighted average)
        composite = (
            rapid["score"] * 0.25 +
            template["score"] * 0.25 +
            inflation["score"] * 0.20 +
            similarity_result["score"] * 0.30
        )
        composite = round(min(composite, 1.0), 2)

        # Determine risk level
        if composite >= 0.6:
            risk_level = "high"
        elif composite >= 0.3:
            risk_level = "medium"
        else:
            risk_level = "low"

        # Build flags list
        flags = []
        if rapid["flagged"]:
            flags.append("Rapid-fire submissions")
        if template["flagged"]:
            flags.append("Template/generic language")
        if inflation["flagged"]:
            flags.append("Urgency inflation")
        if similarity_result["flagged"]:
            flags.append("Near-duplicate text")

        assessment = {
            "complaint_id": complaint.get('id'),
            "complaint_text": text[:200],
            "user_id": user_id,
            "fraud_score": composite,
            "risk_level": risk_level,
            "flags": flags,
            "is_flagged": bool(flags) and composite > 0.35,
            "details": {
                "rapid_fire": rapid,
                "template_language": template,
                "urgency_inflation": inflation,
                "text_similarity": similarity_result
            }
        }

        all_assessments.append(assessment)
        if flags and composite > 0.35:  # Only flag if score exceeds 35%
            results.append(assessment)

    # Sort by score descending
    results.sort(key=lambda x: x["fraud_score"], reverse=True)
    all_assessments.sort(key=lambda x: x["fraud_score"], reverse=True)

    high_risk = len([r for r in results if r["risk_level"] == "high"])
    medium_risk = len([r for r in results if r["risk_level"] == "medium"])

    return {
        "flagged_complaints": results,
        "all_complaints": all_assessments,
        "summary": {
            "total_analyzed": len(complaints),
            "flagged": len(results),
            "high_risk": high_risk,
            "medium_risk": medium_risk,
            "low_risk": len(results) - high_risk - medium_risk
        }
    }
