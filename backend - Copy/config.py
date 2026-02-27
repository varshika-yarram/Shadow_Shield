"""
SentinelX – Dark Web Breach Monitor
config.py – Application configuration
"""

import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'sentinelx-secret-key-change-in-prod')
    DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'
    HOST = os.environ.get('HOST', '0.0.0.0')
    PORT = int(os.environ.get('PORT', 5000))

    # Database
    DATABASE_PATH = os.environ.get(
        'DATABASE_PATH',
        os.path.join(BASE_DIR, '..', 'database', 'sentinelx.db')
    )

    # Have I Been Pwned API
    HIBP_API_KEY = os.environ.get('HIBP_API_KEY', '')
    HIBP_BASE_URL = 'https://haveibeenpwned.com/api/v3'
    HIBP_USER_AGENT = 'SentinelX-DarkWebMonitor/1.0'

    # Scheduler (seconds between automatic breach checks)
    SCHEDULER_INTERVAL = int(os.environ.get('SCHEDULER_INTERVAL', 3600))

    # Alert settings
    EMAIL_ALERTS_ENABLED = os.environ.get('EMAIL_ALERTS_ENABLED', 'False').lower() == 'true'
    SMTP_HOST = os.environ.get('SMTP_HOST', 'smtp.gmail.com')
    SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
    SMTP_USER = os.environ.get('SMTP_USER', '')
    SMTP_PASS = os.environ.get('SMTP_PASS', '')
    ALERT_FROM_EMAIL = os.environ.get('ALERT_FROM_EMAIL', 'alerts@sentinelx.io')

    # Risk scoring thresholds
    RISK_HIGH_THRESHOLD = 70
    RISK_MEDIUM_THRESHOLD = 40


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    SECRET_KEY = os.environ.get('SECRET_KEY')  # Must be set in production


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
