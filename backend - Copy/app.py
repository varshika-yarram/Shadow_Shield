"""
SentinelX – Dark Web Breach Monitor
app.py – Main Flask application entry point
"""

from flask import Flask
from flask_cors import CORS
from database import init_db
from routes.email_routes import email_bp
from routes.breach_routes import breach_bp
from routes.alert_routes import alert_bp
from services.scheduler_service import start_scheduler
from config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Enable CORS for all routes (frontend can be served separately)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Initialize database
    with app.app_context():
        init_db()

    # Register Blueprints
    app.register_blueprint(email_bp, url_prefix='/api')
    app.register_blueprint(breach_bp, url_prefix='/api')
    app.register_blueprint(alert_bp, url_prefix='/api')

    # Start background scheduler
    start_scheduler(app)

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(
        host=app.config.get('HOST', '0.0.0.0'),
        port=app.config.get('PORT', 5000),
        debug=app.config.get('DEBUG', True)
    )
