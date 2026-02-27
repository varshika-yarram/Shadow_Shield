"""
SentinelX – Dark Web Breach Monitor
services/scheduler_service.py – Background breach monitoring scheduler
"""

import threading
import time
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

_scheduler_thread = None
_running = False


def start_scheduler(app):
    """
    Start the background scheduler that periodically checks emails for breaches.
    Runs as a daemon thread – stops when the Flask app stops.
    """
    global _scheduler_thread, _running

    if _scheduler_thread and _scheduler_thread.is_alive():
        logger.info("Scheduler already running.")
        return

    _running = True
    _scheduler_thread = threading.Thread(
        target=_scheduler_loop,
        args=(app,),
        daemon=True,
        name='SentinelX-Scheduler'
    )
    _scheduler_thread.start()
    logger.info("SentinelX background scheduler started.")


def stop_scheduler():
    """Signal the scheduler to stop on next iteration."""
    global _running
    _running = False
    logger.info("SentinelX scheduler stopping...")


def _scheduler_loop(app):
    """
    Main scheduler loop. Checks all monitored emails at the configured interval.
    """
    global _running

    with app.app_context():
        interval = app.config.get('SCHEDULER_INTERVAL', 3600)

        while _running:
            try:
                _check_auto_monitoring_enabled(app)
            except Exception as e:
                logger.error(f"Scheduler error: {e}")

            # Sleep in small increments to allow clean shutdown
            for _ in range(interval):
                if not _running:
                    break
                time.sleep(1)


def _check_auto_monitoring_enabled(app):
    """Check if auto-monitoring is enabled and run breach checks if so."""
    from database import query_db, execute_db
    from services.hibp_service import check_email_breaches
    from services.risk_engine import calculate_risk_score
    from services.alert_service import create_breach_alert

    with app.app_context():
        setting = query_db(
            "SELECT value FROM settings WHERE key = 'auto_monitoring'", one=True
        )
        if not setting or setting['value'] != 'true':
            logger.debug("Auto-monitoring disabled. Skipping scheduled check.")
            return

        emails = query_db("SELECT * FROM monitored_emails")
        if not emails:
            return

        logger.info(f"Scheduler: Checking {len(emails)} email(s) for breaches...")

        for email_row in emails:
            if not _running:
                break

            email_id = email_row['id']
            email_addr = email_row['email']

            try:
                breaches = check_email_breaches(email_addr)
                risk_score = calculate_risk_score(breaches)
                status = 'compromised' if breaches else 'safe'

                execute_db(
                    """UPDATE monitored_emails
                       SET risk_score = ?, status = ?, last_checked = ?
                       WHERE id = ?""",
                    (risk_score, status, datetime.utcnow().isoformat(), email_id)
                )

                # Store new breaches and create alerts
                new_breaches = []
                for b in breaches:
                    existing = query_db(
                        "SELECT id FROM breaches WHERE email_id = ? AND breach_name = ?",
                        (email_id, b['Name']), one=True
                    )
                    if not existing:
                        execute_db(
                            """INSERT INTO breaches
                               (email_id, breach_name, breach_date, data_leaked, severity, description)
                               VALUES (?, ?, ?, ?, ?, ?)""",
                            (
                                email_id, b['Name'], b.get('BreachDate'),
                                ','.join(b.get('DataClasses', [])),
                                'high' if risk_score >= 70 else 'medium',
                                b.get('Description', '')
                            )
                        )
                        new_breaches.append(b['Name'])

                if new_breaches:
                    create_breach_alert(email_id, email_addr, new_breaches, risk_score)
                    logger.info(
                        f"Scheduler: {email_addr} → {len(new_breaches)} new breach(es) found."
                    )

                # Rate limit between emails
                time.sleep(2)

            except Exception as e:
                logger.error(f"Scheduler error checking {email_addr}: {e}")
                continue

        logger.info("Scheduled breach check complete.")
