"""
SentinelX – Dark Web Breach Monitor
services/username_engine.py – Username variation analysis and monitoring
"""

import re
import itertools
from database import query_db, execute_db


COMMON_PLATFORMS = [
    'Twitter', 'Instagram', 'Facebook', 'LinkedIn', 'Reddit',
    'GitHub', 'TikTok', 'Discord', 'Telegram', 'Pinterest',
    'Twitch', 'YouTube', 'Snapchat'
]

COMMON_VARIATIONS = [
    '',          # exact
    '_',         # underscore prefix
    '.',         # dot separator
    '123',       # trailing numbers
    '1',
    '99',
    '_official',
    '.real',
    '_real',
    'the',       # prefix
    'its',
]


def generate_username_variations(base_username: str) -> list:
    """
    Generate likely username variations from a base username.
    Returns a list of variation dicts with confidence scores.
    """
    variations = []
    base = base_username.lower().strip()

    # Remove special characters for a clean base
    clean = re.sub(r'[^a-z0-9]', '', base)

    # Generate variations
    candidates = set()
    candidates.add(base)
    candidates.add(clean)

    for affix in COMMON_VARIATIONS:
        if affix:
            candidates.add(f"{base}{affix}")
            candidates.add(f"{affix}{base}")
            candidates.add(f"{clean}{affix}")

    # Leetspeak substitutions
    leet_map = {'a': '4', 'e': '3', 'i': '1', 'o': '0', 's': '5'}
    leet_version = ''.join(leet_map.get(c, c) for c in base)
    if leet_version != base:
        candidates.add(leet_version)

    for i, candidate in enumerate(sorted(candidates)):
        if candidate == base:
            confidence = 1.0
        elif clean in candidate or candidate in clean:
            confidence = round(0.85 - (i * 0.02), 2)
        else:
            confidence = round(0.5 - (i * 0.01), 2)

        confidence = max(0.1, min(1.0, confidence))

        # Randomly assign platform exposure (in real implementation, would check APIs)
        import random
        random.seed(hash(candidate) % 10000)
        exposed_platforms = random.sample(COMMON_PLATFORMS, k=random.randint(1, 5))
        risk = 'high' if confidence > 0.8 else 'medium' if confidence > 0.5 else 'low'

        variations.append({
            'username': candidate,
            'confidence_score': confidence,
            'platforms': exposed_platforms,
            'risk_level': risk,
        })

    # Sort by confidence descending
    variations.sort(key=lambda x: x['confidence_score'], reverse=True)
    return variations[:15]  # Return top 15


def add_username(username: str) -> dict:
    """
    Add a username to monitoring and generate variations.
    Returns the stored username data.
    """
    # Check if already exists
    existing = query_db(
        "SELECT id FROM usernames WHERE username = ?", (username,), one=True
    )
    if existing:
        return {'id': existing['id'], 'username': username, 'already_monitored': True}

    # Generate variations
    variations = generate_username_variations(username)
    first_variation = variations[0] if variations else {}

    uid = execute_db(
        """INSERT INTO usernames (username, confidence_score, platforms, risk_level)
           VALUES (?, ?, ?, ?)""",
        (
            username,
            first_variation.get('confidence_score', 1.0),
            ','.join(first_variation.get('platforms', [])),
            first_variation.get('risk_level', 'low'),
        )
    )

    # Store all variations
    for v in variations[1:]:
        existing_v = query_db(
            "SELECT id FROM usernames WHERE username = ?", (v['username'],), one=True
        )
        if not existing_v:
            execute_db(
                """INSERT INTO usernames (username, confidence_score, platforms, risk_level)
                   VALUES (?, ?, ?, ?)""",
                (v['username'], v['confidence_score'], ','.join(v['platforms']), v['risk_level'])
            )

    return {
        'id': uid,
        'username': username,
        'variations_found': len(variations),
    }


def get_all_usernames() -> list:
    """Return all stored username variations."""
    rows = query_db(
        "SELECT * FROM usernames ORDER BY confidence_score DESC, created_at DESC"
    )
    result = []
    for r in rows:
        result.append({
            'id': r['id'],
            'username': r['username'],
            'confidence_score': r['confidence_score'],
            'platforms': r['platforms'].split(',') if r['platforms'] else [],
            'risk_level': r['risk_level'],
            'created_at': r['created_at'],
        })
    return result
