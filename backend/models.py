"""
Database models for the Fake News Detection application.
Defines all data structures: QueryRecord, ReportRecord, and User.
"""

from datetime import datetime, timezone
from backend.database import db


class QueryRecord(db.Model):
    """
    Stores each prediction/verification query made by users.
    """
    __tablename__ = "queries"

    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    label = db.Column(db.String(20), nullable=False)  # REAL, FAKE, UNVERIFIABLE
    confidence = db.Column(db.Float, nullable=False)  # 0-99
    verified = db.Column(db.Boolean, default=False)   # Found online verification
    verified_source = db.Column(db.String(512))       # URL of verification source
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<QueryRecord {self.id} - {self.label} ({self.confidence}%)>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'text': self.text[:100] + '...' if len(self.text) > 100 else self.text,
            'label': self.label,
            'confidence': self.confidence,
            'verified': self.verified,
            'verified_source': self.verified_source,
            'created_at': self.created_at.replace(tzinfo=timezone.utc).isoformat() if self.created_at else None
        }


class ReportRecord(db.Model):
    """
    Stores saved reports/summaries of predictions.
    """
    __tablename__ = "reports"
    detail = db.relationship("ReportDetail", uselist=False, cascade="all, delete-orphan", lazy="joined")

    id = db.Column(db.Integer, primary_key=True)
    headline = db.Column(db.String(255), nullable=False)  # First 80 chars of query
    verdict = db.Column(db.String(20), nullable=False)    # REAL or FAKE
    confidence = db.Column(db.Float, nullable=False)      # 0-99
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<ReportRecord {self.id} - {self.verdict}>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'headline': self.headline,
            'text': self.detail.text if self.detail else self.headline,
            'reason': self.detail.reason if self.detail else None,
            'source': self.detail.source if self.detail else None,
            'verdict': self.verdict,
            'confidence': self.confidence,
            'created_at': self.created_at.replace(tzinfo=timezone.utc).isoformat() if self.created_at else None
        }


class ReportDetail(db.Model):
    """Keep existing reports readable without changing their table."""
    __tablename__ = "report_details"
    report_id = db.Column(db.Integer, db.ForeignKey("reports.id"), primary_key=True)
    text = db.Column(db.Text, nullable=False)
    reason = db.Column(db.Text)
    source = db.Column(db.Text)


class User(db.Model):
    """
    User account model (for future authentication system).
    """
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255))  # Will be hashed with bcrypt
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<User {self.email}>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'email': self.email,
            'created_at': self.created_at.replace(tzinfo=timezone.utc).isoformat() if self.created_at else None
        }
