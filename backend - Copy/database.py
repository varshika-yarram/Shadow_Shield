"""
SentinelX – Dark Web Breach Monitor
database.py – SQLite database initialization & connection helpers
"""

import sqlite3
import os
from flask import g, current_app


def get_db():
    """Get a database connection, creating one per request if needed."""
    if 'db' not in g:
        db_path = current_app.config['DATABASE_PATH']
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        g.db = sqlite3.connect(
            db_path,
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row  # Rows accessible as dicts
        g.db.execute("PRAGMA journal_mode=WAL")
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db


def close_db(e=None):
    """Close database connection at end of request."""
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    """Create all tables if they don't exist."""
    db = sqlite3.connect(current_app.config['DATABASE_PATH'])
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")

    db.executescript("""
        CREATE TABLE IF NOT EXISTS monitored_emails (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            email       TEXT    NOT NULL UNIQUE,
            risk_score  INTEGER DEFAULT 0,
            status      TEXT    DEFAULT 'monitoring',
            last_checked TEXT,
            created_at  TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS breaches (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            email_id    INTEGER NOT NULL REFERENCES monitored_emails(id) ON DELETE CASCADE,
            breach_name TEXT    NOT NULL,
            breach_date TEXT,
            data_leaked TEXT,
            severity    TEXT    DEFAULT 'medium',
            description TEXT,
            logo_path   TEXT,
            discovered_at TEXT  DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS alerts (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            email_id    INTEGER REFERENCES monitored_emails(id) ON DELETE CASCADE,
            type        TEXT    DEFAULT 'breach',
            message     TEXT    NOT NULL,
            severity    TEXT    DEFAULT 'medium',
            is_read     INTEGER DEFAULT 0,
            created_at  TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS usernames (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            username        TEXT    NOT NULL,
            confidence_score REAL   DEFAULT 0.0,
            platforms       TEXT,
            risk_level      TEXT    DEFAULT 'low',
            created_at      TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS settings (
            key   TEXT PRIMARY KEY,
            value TEXT
        );
    """)
    db.commit()

    # Default settings
    defaults = [
        ('auto_monitoring', 'true'),
        ('monitoring_interval', '3600'),
        ('email_alerts', 'false'),
        ('sms_alerts', 'false'),
        ('alert_threshold', '40'),
    ]
    for key, val in defaults:
        db.execute(
            "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
            (key, val)
        )
    db.commit()
    db.close()


def query_db(query, args=(), one=False):
    """Execute a SELECT query and return results."""
    cur = get_db().execute(query, args)
    rv = cur.fetchall()
    cur.close()
    return (rv[0] if rv else None) if one else rv


def execute_db(query, args=()):
    """Execute an INSERT/UPDATE/DELETE and commit. Returns lastrowid."""
    db = get_db()
    cur = db.execute(query, args)
    db.commit()
    return cur.lastrowid
