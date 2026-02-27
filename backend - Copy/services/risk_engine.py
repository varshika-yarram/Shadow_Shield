"""
SentinelX – Dark Web Breach Monitor
services/risk_engine.py – Risk score calculation engine
"""

from typing import List


# Data class severity weights
DATA_CLASS_WEIGHTS = {
    'passwords':           30,
    'password hints':      20,
    'credit cards':        25,
    'bank account numbers':25,
    'social security numbers': 30,
    'government issued ids':  25,
    'biometric data':      20,
    'health records':      20,
    'ip addresses':        10,
    'phone numbers':       15,
    'physical addresses':  15,
    'email addresses':      5,
    'usernames':            5,
    'dates of birth':      10,
    'geographic locations': 8,
    'private messages':    18,
    'sexual orientations': 20,
    'political views':     15,
    'security questions and answers': 22,
}


def calculate_risk_score(breaches: List[dict]) -> int:
    """
    Calculate a risk score from 0–100 based on breach data.

    Factors:
    - Number of breaches
    - Types of data leaked (sensitive data = higher weight)
    - Breach recency
    - Breach size (pwn count)
    """
    if not breaches:
        return 0

    total_score = 0

    for breach in breaches:
        breach_score = 0

        # Base score for any breach
        breach_score += 15

        # Data class scoring
        data_classes = [dc.lower() for dc in breach.get('DataClasses', [])]
        for dc in data_classes:
            for key, weight in DATA_CLASS_WEIGHTS.items():
                if key in dc:
                    breach_score += weight
                    break

        # Breach size bonus
        pwn_count = breach.get('PwnCount', 0)
        if pwn_count > 100_000_000:
            breach_score += 10
        elif pwn_count > 10_000_000:
            breach_score += 7
        elif pwn_count > 1_000_000:
            breach_score += 4

        # Recency penalty
        breach_date = breach.get('BreachDate', '')
        if breach_date:
            try:
                from datetime import date
                year = int(breach_date[:4])
                current_year = date.today().year
                years_ago = current_year - year
                if years_ago <= 1:
                    breach_score += 10  # Very recent
                elif years_ago <= 3:
                    breach_score += 5
            except (ValueError, TypeError):
                pass

        total_score += breach_score

    # Cap at 100
    return min(int(total_score), 100)


def get_risk_label(score: int) -> str:
    """Return human-readable risk label."""
    if score >= 70:
        return 'High'
    elif score >= 40:
        return 'Medium'
    elif score > 0:
        return 'Low'
    return 'Safe'


def get_risk_color(score: int) -> str:
    """Return CSS color variable name for risk level."""
    if score >= 70:
        return 'var(--neon-red)'
    elif score >= 40:
        return 'var(--neon-orange)'
    elif score > 0:
        return 'var(--neon-blue)'
    return 'var(--neon-green)'


def calculate_overall_risk(email_scores: List[int]) -> int:
    """Calculate overall risk score from a list of individual scores."""
    if not email_scores:
        return 0
    # Weighted toward the highest risk
    max_score = max(email_scores)
    avg_score = sum(email_scores) / len(email_scores)
    return min(int((max_score * 0.7 + avg_score * 0.3)), 100)
