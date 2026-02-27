"""
SentinelX – Dark Web Breach Monitor
routes/alert_routes.py – Alert management endpoints
"""

from flask import Blueprint, request, jsonify, current_app
from database import query_db, execute_db

alert_bp = Blueprint('alert', __name__)


# ── GET /api/alerts ────────────────────────────────────────────────────────────
@alert_bp.route('/alerts', methods=['GET'])
def get_alerts():
    """Return all alerts, newest first, joined with email address."""
    try:
        rows = query_db(
            """SELECT a.*, me.email as email
               FROM alerts a
               LEFT JOIN monitored_emails me ON a.email_id = me.id
               ORDER BY a.created_at DESC
               LIMIT 200"""
        )
        alerts = [dict(r) for r in rows]
        # Convert is_read int → bool
        for a in alerts:
            a['is_read'] = bool(a['is_read'])
        return jsonify(alerts), 200
    except Exception as e:
        current_app.logger.error(f"Error fetching alerts: {e}")
        return jsonify({'error': 'Failed to fetch alerts'}), 500


# ── PUT /api/alerts/<alert_id>/read ───────────────────────────────────────────
@alert_bp.route('/alerts/<int:alert_id>/read', methods=['PUT'])
def mark_alert_read(alert_id):
    """Mark an alert as read."""
    row = query_db(
        "SELECT id FROM alerts WHERE id = ?", (alert_id,), one=True
    )
    if not row:
        return jsonify({'error': 'Alert not found'}), 404

    execute_db("UPDATE alerts SET is_read = 1 WHERE id = ?", (alert_id,))
    return jsonify({'message': 'Alert marked as read.'}), 200


# ── PUT /api/alerts/read-all ──────────────────────────────────────────────────
@alert_bp.route('/alerts/read-all', methods=['PUT'])
def mark_all_alerts_read():
    """Mark all alerts as read."""
    execute_db("UPDATE alerts SET is_read = 1 WHERE is_read = 0")
    return jsonify({'message': 'All alerts marked as read.'}), 200


# ── DELETE /api/alerts/<alert_id> ─────────────────────────────────────────────
@alert_bp.route('/alerts/<int:alert_id>', methods=['DELETE'])
def delete_alert(alert_id):
    """Delete a specific alert."""
    row = query_db(
        "SELECT id FROM alerts WHERE id = ?", (alert_id,), one=True
    )
    if not row:
        return jsonify({'error': 'Alert not found'}), 404

    execute_db("DELETE FROM alerts WHERE id = ?", (alert_id,))
    return jsonify({'message': 'Alert deleted.'}), 200


# ── GET /api/alerts/unread-count ──────────────────────────────────────────────
@alert_bp.route('/alerts/unread-count', methods=['GET'])
def unread_count():
    """Return count of unread alerts."""
    row = query_db(
        "SELECT COUNT(*) AS cnt FROM alerts WHERE is_read = 0", one=True
    )
    return jsonify({'count': row['cnt'] if row else 0}), 200


# ── GET /api/settings ─────────────────────────────────────────────────────────
@alert_bp.route('/settings', methods=['GET'])
def get_settings():
    """Return all application settings."""
    rows = query_db("SELECT key, value FROM settings")
    settings = {r['key']: r['value'] for r in rows}
    return jsonify(settings), 200


# ── POST /api/settings ────────────────────────────────────────────────────────
@alert_bp.route('/settings', methods=['POST'])
def save_settings():
    """Update one or more settings."""
    data = request.get_json(silent=True) or {}
    for key, value in data.items():
        execute_db(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
            (key, str(value))
        )
    return jsonify({'message': 'Settings saved.'}), 200


# ── GET/POST /api/username-variations & /api/username-monitor ─────────────────
@alert_bp.route('/username-variations', methods=['GET'])
def get_username_variations():
    """Return all monitored username variations."""
    from services.username_engine import get_all_usernames
    try:
        usernames = get_all_usernames()
        return jsonify(usernames), 200
    except Exception as e:
        current_app.logger.error(f"Username variations error: {e}")
        return jsonify({'error': 'Failed to fetch username variations'}), 500


@alert_bp.route('/username-monitor', methods=['POST'])
def add_username_monitor():
    """Add a username for monitoring."""
    from services.username_engine import add_username
    data = request.get_json(silent=True) or {}
    username = data.get('username', '').strip()
    if not username:
        return jsonify({'error': 'Username is required'}), 400

    try:
        result = add_username(username)
        return jsonify({'message': f'Username "{username}" added to monitoring.', 'data': result}), 201
    except Exception as e:
        current_app.logger.error(f"Add username error: {e}")
        return jsonify({'error': 'Failed to add username'}), 500
