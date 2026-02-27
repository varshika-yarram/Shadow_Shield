# SentinelX – Dark Web Breach Monitor

SentinelX is a modern cybersecurity SaaS dashboard that proactively monitors email addresses and usernames for exposure in dark web data breaches. It fetches real-time intelligence via the Have I Been Pwned (HIBP) API and applies a proprietary risk scoring engine to prioritize threats.

## 📁 Project Structure

```text
sentinelx/
│
├── backend/
│   ├── app.py                # Main Flask entry point
│   ├── config.py             # Configuration & environment variables
│   ├── database.py           # SQLite connection & initialization
│   ├── models.py             # Data classes
│   ├── requirements.txt      # Python dependencies
│   │
│   ├── routes/               # API Blueprints
│   │   ├── email_routes.py   # CRUD for monitored emails & manual checks
│   │   ├── breach_routes.py  # Breach history retrieval
│   │   └── alert_routes.py   # System alerts, settings, and username endpoints
│   │
│   └── services/             # Core Business Logic
│       ├── hibp_service.py   # external API integration
│       ├── risk_engine.py    # Risk scoring algorithm (0-100)
│       ├── remediation_engine.py # Context-aware security advice generator
│       ├── username_engine.py    # OSINT username variation & platform scanner
│       ├── alert_service.py  # Alert creation & email dispatch (SMTP)
│       └── scheduler_service.py  # Background daemon for continuous monitoring
│
├── frontend/
│   ├── index.html            # Main SPA Dashboard
│   ├── css/
│   │   └── styles.css        # Dark cyberpunk theme & styling
│   └── js/
│       ├── main.js           # App controller, routing, DOM manipulation
│       ├── api.js            # REST API communication layer
│       ├── charts.js         # Embedded Chart.js visualizations
│       └── alerts.js         # Simulated SMS toasts & alert notifications
│
└── database/                 # Auto-created on first run
    └── sentinelx.db
```

## 🚀 Setup & Installation

### 1. Backend Setup

```bash
cd backend

# Create a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create a .env file (optional)
# HIBP_API_KEY=your_key_here
# EMAIL_ALERTS_ENABLED=True
# SMTP_USER=your_email@gmail.com
# SMTP_PASS=your_app_password
```

### 2. Run the Backend

```bash
python app.py
```
The Flask server will start at `http://localhost:5000` and automatically create the SQLite database in the `database/` folder.

### 3. Run the Frontend

The frontend is completely decoupled via CORS. You can serve it using any simple web server.

```bash
cd frontend
python -m http.server 8000
```
Then open `http://localhost:8000` in your browser.

## ⚙️ How It Works

1. **Dashboard & Monitoring**: Add emails to the watch list. SentinelX scans them against HIBP databases.
2. **Risk Scoring**: Depending on the *type* of data leaked (Passwords vs IP addresses), size, and recency of the breach, SentinelX calculates a threat score.
3. **Alerts & Remediation**: High-risk breaches trigger instant alerts (and optional SMTP emails). The remediation engine provides tailored steps (e.g., "Place a credit freeze" if SSNs are leaked).
4. **Auto-Pilot**: The background `scheduler_service.py` runs daemon threads to periodically re-check all monitored emails.
5. **OSINT Scanner**: The username scanner permutes input handles across variations and leetspeak to map dark-web footprint exposure on separate platforms.

## 🎨 Theme Details
Built with clean Vanilla Javascript, HTML5, and CSS3. Features a unique dark UI, custom glassmorphism modals, CSS Grid layouts, and dynamic neon color-coding based on live threat factors.
