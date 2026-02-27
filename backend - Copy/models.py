"""
SentinelX – Dark Web Breach Monitor
models.py – Data models / plain Python dataclasses for serialization
"""

from dataclasses import dataclass, field, asdict
from typing import Optional, List


@dataclass
class MonitoredEmail:
    id: Optional[int] = None
    email: str = ''
    risk_score: int = 0
    status: str = 'monitoring'
    last_checked: Optional[str] = None
    created_at: Optional[str] = None

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row['id'],
            email=row['email'],
            risk_score=row['risk_score'],
            status=row['status'],
            last_checked=row['last_checked'],
            created_at=row['created_at'],
        )


@dataclass
class Breach:
    id: Optional[int] = None
    email_id: Optional[int] = None
    breach_name: str = ''
    breach_date: Optional[str] = None
    data_leaked: Optional[str] = None
    severity: str = 'medium'
    description: Optional[str] = None
    logo_path: Optional[str] = None
    discovered_at: Optional[str] = None

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row['id'],
            email_id=row['email_id'],
            breach_name=row['breach_name'],
            breach_date=row['breach_date'],
            data_leaked=row['data_leaked'],
            severity=row['severity'],
            description=row['description'],
            logo_path=row['logo_path'],
            discovered_at=row['discovered_at'],
        )


@dataclass
class Alert:
    id: Optional[int] = None
    email_id: Optional[int] = None
    type: str = 'breach'
    message: str = ''
    severity: str = 'medium'
    is_read: bool = False
    created_at: Optional[str] = None
    email: Optional[str] = None  # joined from monitored_emails

    def to_dict(self):
        return {
            'id': self.id,
            'email_id': self.email_id,
            'type': self.type,
            'message': self.message,
            'severity': self.severity,
            'is_read': bool(self.is_read),
            'created_at': self.created_at,
            'email': self.email,
        }

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row['id'],
            email_id=row['email_id'],
            type=row['type'],
            message=row['message'],
            severity=row['severity'],
            is_read=bool(row['is_read']),
            created_at=row['created_at'],
            email=row['email'] if 'email' in row.keys() else None,
        )


@dataclass
class Username:
    id: Optional[int] = None
    username: str = ''
    confidence_score: float = 0.0
    platforms: Optional[str] = None
    risk_level: str = 'low'
    created_at: Optional[str] = None

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'confidence_score': self.confidence_score,
            'platforms': self.platforms.split(',') if self.platforms else [],
            'risk_level': self.risk_level,
            'created_at': self.created_at,
        }

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row['id'],
            username=row['username'],
            confidence_score=row['confidence_score'],
            platforms=row['platforms'],
            risk_level=row['risk_level'],
            created_at=row['created_at'],
        )
