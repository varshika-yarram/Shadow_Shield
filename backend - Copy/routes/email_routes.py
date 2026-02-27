"""
SentinelX – Dark Web Breach Monitor
routes/email_routes.py – Email management endpoints
"""

from flask import Blueprint, request, jsonify, current_app
from database import query_db, execute_db, get_db, close_db
from services.hibp_service import check_email_breaches
from services.risk_engine import calculate_risk_score

email_bp = Blueprint('email', __name__)


@email_bp.teardown_app_request
def close_connection(exception):
    close_db(exception)


# ── GET /api/emails ──────────────────────────────────────────────────────────
@email_bp.route('/emails', methods=['GET'])
def get_emails():
    """Return all monitored email addresses with risk scores."""
    try:
        rows = query_db(
            "SELECT * FROM monitored_emails ORDER BY created_at DESC"
        )
        emails = [dict(r) for r in rows]
        return jsonify(emails), 200
    except Exception as e:
        current_app.logger.error(f"Error fetching emails: {e}")
        return jsonify({'error': 'Failed to fetch emails'}), 500


# ── POST /api/add-email ──────────────────────────────────────────────────────
@email_bp.route('/add-email', methods=['POST'])
def add_email():
    """Add a new email to monitoring."""
    data = request.get_json(silent=True) or {}
    email = data.get('email', '').strip().lower()

    if not email or '@' not in email:
        return jsonify({'error': 'Invalid email address'}), 400

    # Check for duplicate
    existing = query_db(
        "SELECT id FROM monitored_emails WHERE email = ?", (email,), one=True
    )
    if existing:
        return jsonify({'error': 'Email is already being monitored'}), 409

    try:
        email_id = execute_db(
            """INSERT INTO monitored_emails (email, risk_score, status, last_checked)
               VALUES (?, 0, 'monitoring', NULL)""",
            (email,)
        )
        new_email = query_db(
            "SELECT * FROM monitored_emails WHERE id = ?", (email_id,), one=True
        )
        return jsonify({
            'message': f'Email {email} added to monitoring.',
            'email': dict(new_email)
        }), 201
    except Exception as e:
        current_app.logger.error(f"Error adding email: {e}")
        return jsonify({'error': 'Failed to add email'}), 500


# ── DELETE /api/emails/<email_id> ─────────────────────────────────────────────
@email_bp.route('/emails/<int:email_id>', methods=['DELETE'])
def delete_email(email_id):
    """Remove an email from monitoring (cascades to breaches & alerts)."""
    existing = query_db(
        "SELECT id FROM monitored_emails WHERE id = ?", (email_id,), one=True
    )
    if not existing:
        return jsonify({'error': 'Email not found'}), 404

    execute_db("DELETE FROM monitored_emails WHERE id = ?", (email_id,))
    return jsonify({'message': 'Email removed from monitoring.'}), 200


# ── POST /api/emails/<email_id>/check ─────────────────────────────────────────
@email_bp.route('/emails/<int:email_id>/check', methods=['POST'])
def check_email(email_id):
    """Manually trigger a breach check for a specific email."""
    row = query_db(
        "SELECT * FROM monitored_emails WHERE id = ?", (email_id,), one=True
    )
    if not row:
        return jsonify({'error': 'Email not found'}), 404

    try:
        breaches = check_email_breaches(row['email'])
        risk_score = calculate_risk_score(breaches)
        status = 'compromised' if breaches else 'safe'

        execute_db(
            """UPDATE monitored_emails
               SET risk_score = ?, status = ?, last_checked = datetime('now')
               WHERE id = ?""",
            (risk_score, status, email_id)
        )

        # Store new breaches
        for b in breaches:
            existing = query_db(
                "SELECT id FROM breaches WHERE email_id = ? AND breach_name = ?",
                (email_id, b['Name']), one=True
            )
            if not existing:
                execute_db(
                    """INSERT INTO breaches (email_id, breach_name, breach_date, data_leaked, severity, description)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (email_id, b['Name'], b.get('BreachDate'), ','.join(b.get('DataClasses', [])),
                     'high' if risk_score >= 70 else 'medium', b.get('Description', ''))
                )

        updated = query_db(
            "SELECT * FROM monitored_emails WHERE id = ?", (email_id,), one=True
        )
        return jsonify({
            'message': f'Check complete. Found {len(breaches)} breach(es).',
            'email': dict(updated),
            'breaches_found': len(breaches)
        }), 200
    except Exception as e:
        current_app.logger.error(f"Breach check error: {e}")
        return jsonify({'error': 'Failed to check email breaches'}), 500


# ── GET /api/stats ────────────────────────────────────────────────────────────
@email_bp.route('/stats', methods=['GET'])
def get_stats():
    """Return dashboard summary statistics."""
    try:
        total = query_db("SELECT COUNT(*) AS cnt FROM monitored_emails", one=True)['cnt']
        compromised = query_db(
            "SELECT COUNT(*) AS cnt FROM monitored_emails WHERE status = 'compromised'", one=True
        )['cnt']
        safe = query_db(
            "SELECT COUNT(*) AS cnt FROM monitored_emails WHERE status = 'safe'", one=True
        )['cnt']
        avg_risk_row = query_db(
            "SELECT AVG(risk_score) AS avg FROM monitored_emails", one=True
        )
        avg_risk = round(avg_risk_row['avg'] or 0, 1)

        return jsonify({
            'totalEmails': total,
            'compromisedCount': compromised,
            'safeCount': safe,
            'overallRiskScore': avg_risk
        }), 200
    except Exception as e:
        current_app.logger.error(f"Stats error: {e}")
        return jsonify({'error': 'Failed to fetch stats'}), 500


# ── GET/POST /api/monitoring/status and /api/monitoring/toggle ────────────────
@email_bp.route('/monitoring/status', methods=['GET'])
def monitoring_status():
    """Return current auto-monitoring status."""
    enabled_row = query_db(
        "SELECT value FROM settings WHERE key = 'auto_monitoring'", one=True
    )
    enabled = (enabled_row['value'] == 'true') if enabled_row else False
    return jsonify({'enabled': enabled, 'lastChecked': None, 'nextScheduled': None}), 200


@email_bp.route('/monitoring/toggle', methods=['POST'])
def toggle_monitoring():
    """Toggle auto-monitoring on/off."""
    data = request.get_json(silent=True) or {}
    enabled = data.get('enabled', True)
    execute_db(
        "INSERT OR REPLACE INTO settings (key, value) VALUES ('auto_monitoring', ?)",
        ('true' if enabled else 'false',)
    )
    return jsonify({'message': 'Monitoring toggled.', 'enabled': enabled}), 200
