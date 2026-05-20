"""
CivicResolve AI — NLP Processing Engine
Multilingual normalization, sector classification, urgency detection, and PII stripping.
"""
import re
from collections import Counter

# ─── Sector Classification Keywords ───────────────────────────
SECTOR_KEYWORDS = {
    "Water & Sanitation": [
        "water", "pipe", "pipeline", "tap", "supply", "drinking", "bore", "well",
        "sewage", "drainage", "sanitation", "toilet", "latrine", "handpump",
        "contaminated", "dirty water", "no water", "water shortage", "leak",
        "overflow", "drain", "clogged", "flood", "waterlogging"
    ],
    "Roads & Infrastructure": [
        "road", "pothole", "bridge", "highway", "footpath", "pavement", "sidewalk",
        "construction", "building", "crack", "damage", "broken road", "street",
        "lane", "flyover", "underpass", "divider", "signal", "path", "tar"
    ],
    "Electricity": [
        "electricity", "power", "outage", "blackout", "transformer", "wire",
        "pole", "meter", "billing", "voltage", "current", "electric", "load",
        "shedding", "no light", "power cut", "short circuit", "solar", "energy",
        "streetlight", "street light", "lamp post"
    ],
    "Public Health": [
        "hospital", "health", "doctor", "medicine", "clinic", "disease", "virus",
        "fever", "sick", "ambulance", "vaccination", "vaccine", "nurse", "medical",
        "epidemic", "dengue", "malaria", "treatment", "pharmacy", "health centre"
    ],
    "Waste Management": [
        "garbage", "waste", "trash", "dump", "dustbin", "bin", "recycling",
        "litter", "rubbish", "debris", "stench", "smell", "decompose",
        "segregation", "compost", "landfill", "plastic", "cleanup"
    ],
    "Transport": [
        "bus", "train", "transport", "traffic", "vehicle", "auto", "rickshaw",
        "parking", "congestion", "accident", "public transport", "metro",
        "ticket", "fare", "route", "schedule", "cab", "taxi"
    ],
    "Environmental Issues": [
        "pollution", "environment", "tree", "forest", "river", "air quality",
        "smoke", "noise", "chemical", "factory", "emission", "groundwater",
        "deforestation", "wildlife", "lake", "pond", "green", "carbon"
    ],
    "Social Welfare Delivery": [
        "pension", "subsidy", "ration", "card", "welfare", "scheme", "benefit",
        "employment", "mgnrega", "job", "wage", "farmer", "kisan", "bpl",
        "housing", "awas", "scholarship", "certificate", "caste"
    ],
    "Disaster Response": [
        "flood", "earthquake", "cyclone", "hurricane", "storm", "disaster",
        "emergency", "rescue", "relief", "evacuation", "landslide", "fire",
        "drought", "tsunami", "collapse", "warning"
    ]
}

# ─── Urgency Keywords ─────────────────────────────────────────
URGENCY_MARKERS = {
    "emergency": ["emergency", "urgent", "life threatening", "death", "dying",
                   "collapse", "fire", "flood", "drowning", "accident", "critical",
                   "immediate", "danger", "rescue", "sos"],
    "critical": ["very serious", "severe", "major", "dangerous", "hazardous",
                  "contaminated", "epidemic", "outbreak", "multiple", "widespread"],
    "high": ["serious", "broken", "no supply", "no water", "no electricity",
             "for weeks", "for months", "children", "elderly", "pregnant",
             "disabled", "school", "hospital affected"],
    "medium": ["inconvenience", "delay", "waiting", "slow", "irregular",
               "complaint", "request", "issue", "problem"],
}

# ─── Multilingual Detection ───────────────────────────────────
HINDI_CHARS = re.compile(r'[\u0900-\u097F]')
TAMIL_CHARS = re.compile(r'[\u0B80-\u0BFF]')
MALAYALAM_CHARS = re.compile(r'[\u0D00-\u0D7F]')
KANNADA_CHARS = re.compile(r'[\u0C80-\u0CFF]')
TELUGU_CHARS = re.compile(r'[\u0C00-\u0C7F]')


def detect_language(text: str) -> str:
    """Simple language detection based on character scripts."""
    if HINDI_CHARS.search(text):
        return "hindi"
    if TAMIL_CHARS.search(text):
        return "tamil"
    if MALAYALAM_CHARS.search(text):
        return "malayalam"
    if KANNADA_CHARS.search(text):
        return "kannada"
    if TELUGU_CHARS.search(text):
        return "telugu"
    return "english"


def preprocess_text(text: str) -> str:
    """Normalize and clean text for NLP processing."""
    # Lowercase
    text = text.lower().strip()
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s.,!?;:\'-]', '', text)
    return text


def classify_sector(text: str) -> tuple:
    """Classify complaint into governance sector(s).
    Returns (primary_sector, confidence, all_matching_sectors)."""
    text_lower = preprocess_text(text)
    words = set(text_lower.split())

    sector_scores = {}
    for sector, keywords in SECTOR_KEYWORDS.items():
        score = 0
        matched_keywords = []
        for kw in keywords:
            if ' ' in kw:  # Multi-word keyword
                if kw in text_lower:
                    score += 2
                    matched_keywords.append(kw)
            elif kw in words:
                score += 1
                matched_keywords.append(kw)
        if score > 0:
            sector_scores[sector] = {"score": score, "keywords": matched_keywords}

    if not sector_scores:
        return ("Social Welfare Delivery", 0.3, [{"sector": "Social Welfare Delivery", "score": 0.3}])

    # Sort by score
    sorted_sectors = sorted(sector_scores.items(), key=lambda x: x[1]["score"], reverse=True)
    top_sector = sorted_sectors[0][0]
    top_score = sorted_sectors[0][1]["score"]
    max_possible = len(SECTOR_KEYWORDS[top_sector])
    confidence = min(top_score / max(max_possible * 0.3, 1), 1.0)

    all_sectors = [
        {"sector": s, "score": round(d["score"] / max(len(SECTOR_KEYWORDS[s]) * 0.3, 1), 2),
         "keywords": d["keywords"]}
        for s, d in sorted_sectors
    ]

    return (top_sector, round(confidence, 2), all_sectors)


def detect_cross_sector(text: str) -> list:
    """Detect if complaint spans multiple governance sectors."""
    _, _, all_sectors = classify_sector(text)
    # If 2+ sectors have meaningful scores, it's cross-sector
    significant = [s for s in all_sectors if s["score"] >= 0.3]
    return significant if len(significant) > 1 else []


def extract_urgency(text: str) -> tuple:
    """Detect urgency level from complaint text.
    Returns (priority_level, matched_markers)."""
    text_lower = preprocess_text(text)

    for level in ["emergency", "critical", "high", "medium"]:
        matched = []
        for marker in URGENCY_MARKERS[level]:
            if marker in text_lower:
                matched.append(marker)
        if matched:
            return (level, matched)

    return ("low", [])


def extract_entities(text: str) -> dict:
    """Extract basic entities from complaint text."""
    entities = {
        "locations": [],
        "organizations": [],
        "time_references": [],
        "quantities": []
    }

    # Location patterns
    location_patterns = [
        r'\b(?:village|town|city|district|ward|area|street|road|lane|colony|nagar|puram|pur|ganj|bad)\s+[\w\s]+',
        r'\b(?:near|behind|opposite|adjacent to|next to)\s+[\w\s]+',
    ]
    for pattern in location_patterns:
        matches = re.findall(pattern, text.lower())
        entities["locations"].extend([m.strip() for m in matches])

    # Time references
    time_patterns = [
        r'\b(?:today|yesterday|last week|last month|since \w+|for \d+ (?:days|weeks|months|years))',
        r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b'
    ]
    for pattern in time_patterns:
        matches = re.findall(pattern, text.lower())
        entities["time_references"].extend(matches)

    # Quantities
    qty_pattern = r'\b\d+\s*(?:people|families|houses|homes|residents|students|patients|workers)\b'
    entities["quantities"] = re.findall(qty_pattern, text.lower())

    return entities


def generate_summary(text: str, max_words: int = 30) -> str:
    """Generate a concise summary of the complaint."""
    sentences = re.split(r'[.!?]+', text.strip())
    sentences = [s.strip() for s in sentences if s.strip()]
    if not sentences:
        return text[:150]

    # Take the first sentence and truncate if needed
    summary = sentences[0]
    words = summary.split()
    if len(words) > max_words:
        summary = ' '.join(words[:max_words]) + '...'
    return summary
