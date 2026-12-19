"""
Feedback Model — User Corrections

Stores user corrections to predictions.
Only approved corrections (agreed by 3+ users OR admin) are used for
any future model improvement — preventing feedback poisoning.
"""

from datetime import datetime
from backend.database import db


class Feedback(db.Model):
    __tablename__ = "feedback"

    id              = db.Column(db.Integer, primary_key=True)
    query_text      = db.Column(db.Text, nullable=False)
    predicted_label = db.Column(db.String(20), nullable=False)  # what system said
    correct_label   = db.Column(db.String(20), nullable=False)  # what user says
    user_id         = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    approved        = db.Column(db.Boolean, default=False)       # admin/consensus approved
    agreement_count = db.Column(db.Integer, default=1)           # how many users agree
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id":              self.id,
            "query_text":      self.query_text[:100] + "..." if len(self.query_text) > 100 else self.query_text,
            "predicted_label": self.predicted_label,
            "correct_label":   self.correct_label,
            "approved":        self.approved,
            "agreement_count": self.agreement_count,
            "created_at":      self.created_at.isoformat() if self.created_at else None,
        }
