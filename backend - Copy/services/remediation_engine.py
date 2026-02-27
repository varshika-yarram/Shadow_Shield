"""
SentinelX – Dark Web Breach Monitor
services/remediation_engine.py – Security remediation recommendation engine
"""

from database import query_db


def generate_remediation_steps() -> list:
    """
    Generate prioritized remediation steps based on current breach data.
    Returns a list of step dicts sorted by priority.
    """
    steps = []

    # Fetch current breach landscape to tailor advice
    breaches = query_db(
        """SELECT b.data_leaked, b.severity, me.email
           FROM breaches b
           JOIN monitored_emails me ON b.email_id = me.id
           ORDER BY b.discovered_at DESC"""
    )

    # Aggregate leaked data types
    leaked_types = set()
    has_high_severity = False
    affected_emails = set()

    for b in breaches:
        if b['data_leaked']:
            for dt in b['data_leaked'].split(','):
                leaked_types.add(dt.strip().lower())
        if b['severity'] in ('high', 'critical'):
            has_high_severity = True
        if b['email']:
            affected_emails.add(b['email'])

    # ── Always-recommended steps ─────────────────────────────────────────────
    steps.append({
        'step': 1,
        'title': 'Change Compromised Passwords Immediately',
        'description': (
            'Update passwords for all accounts associated with breached emails. '
            'Use a unique, strong password (16+ characters) for each account.'
        ),
        'priority': 'critical',
        'icon': '🔑'
    })

    steps.append({
        'step': 2,
        'title': 'Enable Two-Factor Authentication (2FA)',
        'description': (
            'Add an extra layer of security using an authenticator app (Google Authenticator, '
            'Authy) on all important accounts including email, banking, and social media.'
        ),
        'priority': 'high',
        'icon': '📱'
    })

    steps.append({
        'step': 3,
        'title': 'Use a Password Manager',
        'description': (
            'Start using a reputable password manager (Bitwarden, 1Password) to generate '
            'and securely store unique passwords for every account.'
        ),
        'priority': 'high',
        'icon': '🔒'
    })

    # ── Conditional steps based on leaked data types ──────────────────────────
    if any(t in leaked_types for t in ['credit card', 'bank', 'financial']):
        steps.append({
            'step': len(steps) + 1,
            'title': 'Monitor Your Financial Accounts',
            'description': (
                'Financial data was leaked. Immediately contact your bank, place a fraud alert, '
                'and review recent transactions for unauthorized charges.'
            ),
            'priority': 'critical',
            'icon': '💳'
        })

    if any(t in leaked_types for t in ['social security', 'government', 'national id']):
        steps.append({
            'step': len(steps) + 1,
            'title': 'Place a Credit Freeze',
            'description': (
                'Government-issued ID or SSN was exposed. Contact credit bureaus (Equifax, Experian, '
                'TransUnion) to freeze your credit and prevent identity theft.'
            ),
            'priority': 'critical',
            'icon': '🏛️'
        })

    if any(t in leaked_types for t in ['phone', 'address', 'location']):
        steps.append({
            'step': len(steps) + 1,
            'title': 'Watch for Phishing & SIM Swap Attacks',
            'description': (
                'Your phone number or address was exposed. Be extra vigilant about unsolicited '
                'calls, texts, and emails. Contact your carrier to add a SIM swap protection PIN.'
            ),
            'priority': 'medium',
            'icon': '📞'
        })

    # ── General best practices ────────────────────────────────────────────────
    steps.append({
        'step': len(steps) + 1,
        'title': 'Check for Unauthorized Account Access',
        'description': (
            'Review login history on all your accounts. Log out of all sessions, '
            'revoke third-party app permissions, and look for suspicious activity.'
        ),
        'priority': 'medium',
        'icon': '🔎'
    })

    steps.append({
        'step': len(steps) + 1,
        'title': 'Set Up Dark Web Monitoring',
        'description': (
            'Continue using SentinelX for ongoing monitoring. Enable auto-monitoring '
            'to get real-time alerts when new breaches are detected.'
        ),
        'priority': 'low',
        'icon': '🛡️'
    })

    return steps
