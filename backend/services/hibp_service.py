"""
SentinelX – Dark Web Breach Monitor
services/hibp_service.py – Have I Been Pwned (HIBP) API integration
"""

import time
import requests
from flask import current_app


def check_email_breaches(email: str) -> list:
    """
    Query the HIBP API for breaches associated with the given email.
    Returns a list of breach dicts or empty list if none found.

    HIBP API Docs: https://haveibeenpwned.com/API/v3#BreachesForAccount
    Rate limit: 1 request/1.5 seconds for free tier.
    Requires API key for production.
    """
    api_key = current_app.config.get('HIBP_API_KEY', '')
    base_url = current_app.config.get('HIBP_BASE_URL', 'https://haveibeenpwned.com/api/v3')
    user_agent = current_app.config.get('HIBP_USER_AGENT', 'SentinelX/1.0')

    if not api_key:
        current_app.logger.warning(
            "HIBP_API_KEY not configured. Returning mock data for development."
        )
        return _mock_breaches(email)

    headers = {
        'hibp-api-key': api_key,
        'user-agent': user_agent,
    }
    url = f"{base_url}/breachedaccount/{email}?truncateResponse=false"

    try:
        time.sleep(1.6)  # Respect HIBP rate limit
        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            return []  # No breaches found — good!
        elif response.status_code == 429:
            current_app.logger.warning("HIBP rate limit hit. Waiting...")
            time.sleep(5)
            return []
        else:
            current_app.logger.error(
                f"HIBP API error {response.status_code}: {response.text}"
            )
            return []
    except requests.exceptions.RequestException as e:
        current_app.logger.error(f"HIBP request failed: {e}")
        return []


def get_breach_details(breach_name: str) -> dict:
    """
    Fetch details of a single breach by name.
    Returns breach dict or empty dict on failure.
    """
    api_key = current_app.config.get('HIBP_API_KEY', '')
    base_url = current_app.config.get('HIBP_BASE_URL', 'https://haveibeenpwned.com/api/v3')
    user_agent = current_app.config.get('HIBP_USER_AGENT', 'SentinelX/1.0')

    if not api_key:
        return {}

    headers = {
        'hibp-api-key': api_key,
        'user-agent': user_agent,
    }
    try:
        response = requests.get(
            f"{base_url}/breach/{breach_name}",
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            return response.json()
        return {}
    except requests.exceptions.RequestException as e:
        current_app.logger.error(f"HIBP breach detail request failed: {e}")
        return {}


def _mock_breaches(email: str) -> list:
    """
    Return mock breach data for development/testing when no API key is set.
    """
    if 'test' in email.lower() or 'example' in email.lower():
        return []  # Clean email for testing

    return [
        {
            'Name': 'AdobeDevBreach',
            'Title': 'Adobe Dev',
            'BreachDate': '2023-01-12',
            'DataClasses': ['Email addresses', 'Passwords', 'Usernames'],
            'Description': 'Mock breach for development purposes.',
            'IsVerified': True,
            'PwnCount': 152445165,
        },
        {
            'Name': 'LinkedInBreach2021',
            'Title': 'LinkedIn 2021',
            'BreachDate': '2021-06-22',
            'DataClasses': ['Email addresses', 'Phone numbers', 'Full names'],
            'Description': 'Mock LinkedIn breach for development.',
            'IsVerified': True,
            'PwnCount': 700000000,
        }
    ]
