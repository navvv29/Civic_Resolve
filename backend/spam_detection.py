"""
CivicResolve AI — Spam / Gibberish Detection
Detects random text (keyboard mashing, gibberish, random characters) and rejects it.
"""
import re
import math

# Common English words (top ~200) for quick dictionary check
_COMMON_WORDS = set("""
the be to of and a in that have i it for not on with he as you do at this but his by from they we
say her she or an will my one all would there their what so up out if about who get which go me
when make can like time no just him know take people into year your good some could them see other
than then now look only come its over think also back after use two how our work first well way even
new want because any these give day most us water road house light street good bad public area
problem issue complaint help need please work repair fix damage broken close open clean dirty
government officer department ward block district state panchayat municipality corporation village
town city council assembly parliament minister chief collector commissioner inspector police station
supply drainage garbage waste sewage rain flood bridge building school hospital temple church mosque
market shop bus auto train railway electricity power transformer cable wire pole lamp post signal
traffic accident pothole tar cement concrete pipe tap borewell tank well river canal lake pond
""".split())

# Hindi common words
_HINDI_WORDS = set("""
है हैं में को का की के से पर और के यह वह हम उन इस मेरा मेरी आप नहीं हो सकता कर
पानी सड़क बिजली सरकार शिकायत समस्या गंदा टूटा मरम्मत करें मदद जरूरत कृपया
""".split())


def _vowel_ratio(text: str) -> float:
    """Fraction of alphabetic characters that are vowels."""
    alpha = [c for c in text.lower() if c.isalpha()]
    if not alpha:
        return 0.0
    vowels = sum(1 for c in alpha if c in 'aeiou')
    return vowels / len(alpha)


def _digit_ratio(text: str) -> float:
    """Fraction of non-space characters that are digits."""
    chars = [c for c in text if not c.isspace()]
    if not chars:
        return 0.0
    return sum(1 for c in chars if c.isdigit()) / len(chars)


def _special_ratio(text: str) -> float:
    """Fraction of non-space characters that are special characters."""
    chars = [c for c in text if not c.isspace()]
    if not chars:
        return 0.0
    return sum(1 for c in chars if not c.isalnum()) / len(chars)


def _max_repeat(text: str) -> int:
    """Longest run of the same character."""
    if not text:
        return 0
    max_run = 1
    run = 1
    for i in range(1, len(text)):
        if text[i] == text[i - 1]:
            run += 1
            max_run = max(max_run, run)
        else:
            run = 1
    return max_run


def _word_match_ratio(text: str) -> float:
    """Fraction of words that match known dictionary words."""
    words = re.findall(r'[a-zA-Z\u0900-\u097F]{2,}', text.lower())
    if not words:
        return 0.0
    matched = sum(1 for w in words if w in _COMMON_WORDS or w in _HINDI_WORDS)
    return matched / len(words)


def _entropy(text: str) -> float:
    """Shannon entropy of the text characters."""
    if not text:
        return 0.0
    freq = {}
    for c in text.lower():
        freq[c] = freq.get(c, 0) + 1
    length = len(text)
    return -sum((count / length) * math.log2(count / length) for count in freq.values())


def _max_consonant_streak(text: str) -> int:
    """Longest consecutive consonants (no vowels) in a word."""
    vowels = set('aeiouAEIOU ')
    max_streak = 0
    streak = 0
    for c in text:
        if c.isalpha() and c not in vowels:
            streak += 1
            max_streak = max(max_streak, streak)
        else:
            streak = 0
    return max_streak


def is_spam(text: str) -> dict:
    """
    Analyze text for gibberish/spam characteristics.
    Returns {'is_spam': bool, 'reason': str, 'confidence': float}
    """
    if not text or not text.strip():
        return {'is_spam': True, 'reason': 'Empty text', 'confidence': 1.0}

    cleaned = text.strip()

    # Very short text (less than 10 chars non-space)
    non_space = cleaned.replace(' ', '')
    if len(non_space) < 5:
        return {'is_spam': True, 'reason': 'Text too short to be a valid complaint', 'confidence': 0.9}

    # All same character repeated
    if len(set(non_space.lower())) <= 2:
        return {'is_spam': True, 'reason': 'Repetitive characters detected', 'confidence': 0.95}

    # Character repeats: "aaaaaaa" or "hhhhhh"
    if _max_repeat(cleaned) >= 5:
        return {'is_spam': True, 'reason': 'Excessive character repetition detected', 'confidence': 0.9}

    # Pure numbers or mostly digits
    if _digit_ratio(cleaned) > 0.7:
        return {'is_spam': True, 'reason': 'Text is mostly numbers — please describe your issue in words', 'confidence': 0.85}

    # Mostly special characters
    if _special_ratio(cleaned) > 0.5:
        return {'is_spam': True, 'reason': 'Text contains too many special characters', 'confidence': 0.85}

    # Check if text has real words
    ascii_part = re.sub(r'[^\x00-\x7F]', '', cleaned)
    if ascii_part and len(ascii_part) > 10:
        vr = _vowel_ratio(ascii_part)
        # Normal English has ~38-42% vowels. Gibberish is usually < 15% or > 60%
        if vr < 0.12:
            return {'is_spam': True, 'reason': 'Text appears to be random characters — no recognizable words found', 'confidence': 0.85}

        # Very long consonant streaks (keyboard mashing: "asdfghjkl")
        if _max_consonant_streak(ascii_part) >= 7:
            return {'is_spam': True, 'reason': 'Text appears to be keyboard mashing — please type a real complaint', 'confidence': 0.88}

        # Dictionary check - if very few words are real
        wmr = _word_match_ratio(ascii_part)
        words = re.findall(r'[a-zA-Z]{2,}', ascii_part)
        if len(words) >= 3 and wmr < 0.1:
            return {'is_spam': True, 'reason': 'No recognizable words found — please describe your issue clearly', 'confidence': 0.8}

    # Check for Devanagari / Indian languages — allow through if present
    if re.search(r'[\u0900-\u0D7F]', cleaned):
        # Indian script detected, likely a valid complaint in a regional language
        return {'is_spam': False, 'reason': '', 'confidence': 0.0}

    # Passed all checks
    return {'is_spam': False, 'reason': '', 'confidence': 0.0}
