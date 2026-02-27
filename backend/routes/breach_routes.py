"""
SentinelX – Dark Web Breach Monitor
routes/breach_routes.py – Breach history endpoints
"""

from flask import Blueprint, jsonify, current_app
from database import query_db

breach_bp = Blueprint('breach', __name__)


# ── GET /api/breaches/<email_id> ───────────────────────────────────────────────
@breach_bp.route('/breaches/<int:email_id>', methods=['GET'])
def get_breaches(email_id):
    """Return all breaches associated with a specific monitored email."""
    # Verify the email exists
    email_row = query_db(
        "SELECT id, email FROM monitored_emails WHERE id = ?", (email_id,), one=True
    )
    if not email_row:
        return jsonify({'error': 'Email not found'}), 404

    try:
        rows = query_db(
            """SELECT * FROM breaches
               WHERE email_id = ?
               ORDER BY discovered_at DESC""",
            (email_id,)
        )
        breaches = [dict(r) for r in rows]
        return jsonify({
            'email': email_row['email'],
            'email_id': email_id,
            'breaches': breaches,
            'total': len(breaches)
        }), 200
    except Exception as e:
        current_app.logger.error(f"Error fetching breaches: {e}")
        return jsonify({'error': 'Failed to fetch breaches'}), 500


# ── GET /api/breaches ──────────────────────────────────────────────────────────
@breach_bp.route('/breaches', methods=['GET'])
def get_all_breaches():
    """Return all breaches across all monitored emails (joined with email address)."""
    try:
        rows = query_db(
            """SELECT b.*, me.email as email_address
               FROM breaches b
               JOIN monitored_emails me ON b.email_id = me.id
               ORDER BY b.discovered_at DESC
               LIMIT 100"""
        )
        breaches = [dict(r) for r in rows]
        return jsonify(breaches), 200
    except Exception as e:
        current_app.logger.error(f"Error fetching all breaches: {e}")
        return jsonify({'error': 'Failed to fetch breaches'}), 500


# ── GET /api/remediation ───────────────────────────────────────────────────────
@breach_bp.route('/remediation', methods=['GET'])
def get_remediation():
    """Return remediation steps based on current breach data."""
    from services.remediation_engine import generate_remediation_steps
    try:
        steps = generate_remediation_steps()
        return jsonify(steps), 200
    except Exception as e:
        current_app.logger.error(f"Remediation error: {e}")
        return jsonify({'error': 'Failed to generate remediation steps'}), 500
