"""
CivicResolve AI — AI Image Analysis Engine
Perceptual hashing for duplicate detection + rule-based image analysis.
Uses average hash (aHash) for robust perceptual comparison.
"""
import hashlib
import io
import os
import json
from PIL import Image

# ─── Perceptual Hashing (Average Hash) ────────────────────────

def compute_image_hash(image_bytes: bytes, hash_size: int = 8) -> str:
    """
    Compute perceptual hash (average hash) of an image.
    Resizes to hash_size x hash_size, converts to grayscale,
    computes average pixel value, creates binary hash.
    Returns hex string representation of the hash.
    """
    img = Image.open(io.BytesIO(image_bytes))
    # Resize to small square (removes high frequency detail)
    img = img.resize((hash_size, hash_size), Image.LANCZOS).convert('L')
    pixels = list(img.getdata())
    avg = sum(pixels) / len(pixels)
    # Create binary hash: 1 if pixel >= average, else 0
    bits = ''.join('1' if p >= avg else '0' for p in pixels)
    # Convert binary string to hex
    return hex(int(bits, 2))[2:].zfill(hash_size * hash_size // 4)


def compute_file_hash(image_bytes: bytes) -> str:
    """Compute SHA-256 cryptographic hash for exact duplicate detection."""
    return hashlib.sha256(image_bytes).hexdigest()


def hamming_distance(hash_a: str, hash_b: str) -> int:
    """Compute Hamming distance between two hex hash strings."""
    if len(hash_a) != len(hash_b):
        return max(len(hash_a), len(hash_b)) * 4  # max distance
    bin_a = bin(int(hash_a, 16))[2:]
    bin_b = bin(int(hash_b, 16))[2:]
    # Pad to same length
    max_len = max(len(bin_a), len(bin_b))
    bin_a = bin_a.zfill(max_len)
    bin_b = bin_b.zfill(max_len)
    return sum(a != b for a, b in zip(bin_a, bin_b))


def compare_hashes(hash_a: str, hash_b: str) -> dict:
    """
    Compare two perceptual hashes.
    Returns similarity percentage and match classification.
    """
    distance = hamming_distance(hash_a, hash_b)
    total_bits = max(len(hash_a), 1) * 4  # each hex char = 4 bits
    similarity = round((1 - distance / total_bits) * 100, 1)

    if distance == 0:
        classification = "exact_match"
    elif distance <= 5:
        classification = "near_duplicate"
    elif distance <= 10:
        classification = "similar"
    else:
        classification = "different"

    return {
        "hamming_distance": distance,
        "similarity_pct": similarity,
        "classification": classification,
        "is_duplicate": distance <= 5
    }


def find_duplicate_images(new_hash: str, existing_records: list, threshold: int = 5) -> list:
    """
    Scan existing image hashes for near-duplicates.
    existing_records: list of dicts with 'image_hash' and 'complaint_id' keys.
    Returns list of matches with similarity info.
    """
    matches = []
    for record in existing_records:
        existing_hash = record.get('image_hash', '')
        if not existing_hash:
            continue
        result = compare_hashes(new_hash, existing_hash)
        if result['hamming_distance'] <= threshold:
            matches.append({
                "complaint_id": record.get('complaint_id'),
                "attachment_id": record.get('id'),
                "filename": record.get('filename', ''),
                **result
            })
    # Sort by distance (closest first)
    matches.sort(key=lambda x: x['hamming_distance'])
    return matches


# ─── AI Image Analysis (Rule-Based) ──────────────────────────

# Sector-contextual tags based on image properties
SECTOR_IMAGE_TAGS = {
    "Water & Sanitation": ["water damage", "flooding", "sewage overflow", "dirty water",
                           "broken pipeline", "stagnant water"],
    "Roads & Infrastructure": ["pothole", "road damage", "broken bridge", "construction debris",
                                "cracked pavement", "unsafe structure"],
    "Electricity": ["fallen wire", "damaged transformer", "broken streetlight",
                    "power line issue", "electrical hazard"],
    "Waste Management": ["garbage accumulation", "overflowing bin", "illegal dumping",
                         "waste pile", "unsegregated waste"],
    "Environmental Issues": ["pollution evidence", "deforestation", "water body damage",
                             "smoke emission", "industrial waste"],
    "Public Health": ["unsanitary conditions", "health hazard evidence",
                      "mosquito breeding ground", "contamination evidence"],
}


def analyze_image(image_bytes: bytes, sector_hint: str = "", filename: str = "") -> dict:
    """
    Analyze an uploaded image and return metadata + AI-generated tags.
    Rule-based analysis using image properties and sector context.
    """
    img = Image.open(io.BytesIO(image_bytes))
    width, height = img.size
    file_size_kb = round(len(image_bytes) / 1024, 1)
    img_format = img.format or "UNKNOWN"
    mode = img.mode  # RGB, RGBA, L, etc.

    # Compute brightness (average luminance)
    grayscale = img.convert('L')
    pixels = list(grayscale.getdata())
    avg_brightness = round(sum(pixels) / len(pixels), 1)

    # Determine lighting condition
    if avg_brightness < 50:
        lighting = "very_dark"
    elif avg_brightness < 100:
        lighting = "dark"
    elif avg_brightness < 180:
        lighting = "normal"
    else:
        lighting = "bright"

    # Compute image quality score (simple heuristic based on size and resolution)
    resolution_score = min((width * height) / (1920 * 1080), 1.0)
    size_score = min(file_size_kb / 500, 1.0)  # 500KB as "good" baseline
    quality_score = round((resolution_score * 0.6 + size_score * 0.4) * 100, 1)

    # Generate sector-contextual tags
    contextual_tags = []
    if sector_hint and sector_hint in SECTOR_IMAGE_TAGS:
        contextual_tags = SECTOR_IMAGE_TAGS[sector_hint][:3]

    # Determine if image is likely evidence
    is_evidence_grade = (
        width >= 640 and height >= 480 and
        file_size_kb >= 50 and
        lighting in ("normal", "bright")
    )

    analysis = {
        "dimensions": f"{width}x{height}",
        "width": width,
        "height": height,
        "format": img_format,
        "color_mode": mode,
        "file_size_kb": file_size_kb,
        "avg_brightness": avg_brightness,
        "lighting_condition": lighting,
        "quality_score": quality_score,
        "is_evidence_grade": is_evidence_grade,
        "sector_contextual_tags": contextual_tags,
        "filename": filename,
        "analysis_notes": []
    }

    # Add analysis notes
    if not is_evidence_grade:
        if width < 640 or height < 480:
            analysis["analysis_notes"].append("Low resolution — may not be suitable as evidence")
        if lighting in ("very_dark", "dark"):
            analysis["analysis_notes"].append("Dark image — details may be difficult to verify")
        if file_size_kb < 20:
            analysis["analysis_notes"].append("Very small file size — possible screenshot or compressed image")

    if file_size_kb > 5000:
        analysis["analysis_notes"].append("Large file — high detail image captured")

    return analysis


def validate_image(image_bytes: bytes, max_size_mb: float = 5.0) -> dict:
    """Validate uploaded image file."""
    file_size_mb = len(image_bytes) / (1024 * 1024)

    if file_size_mb > max_size_mb:
        return {"valid": False, "error": f"File too large ({file_size_mb:.1f}MB). Maximum is {max_size_mb}MB."}

    try:
        img = Image.open(io.BytesIO(image_bytes))
        img.verify()  # Verify it's a valid image
        img = Image.open(io.BytesIO(image_bytes))  # Re-open after verify
        if img.format not in ('JPEG', 'PNG', 'GIF', 'BMP', 'WEBP', 'TIFF'):
            return {"valid": False, "error": f"Unsupported format: {img.format}. Use JPEG, PNG, GIF, BMP, or WEBP."}
        return {"valid": True, "format": img.format, "size_mb": round(file_size_mb, 2)}
    except Exception as e:
        return {"valid": False, "error": f"Invalid image file: {str(e)}"}
