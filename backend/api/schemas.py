"""
Request/Response schemas for the Fake News Detection API.
Defines data structures for validation and serialization.
"""

from dataclasses import dataclass
from typing import Optional, List, Dict, Any


@dataclass
class PredictRequest:
    """Schema for prediction request."""
    text: str

    @classmethod
    def from_dict(cls, data: dict) -> 'PredictRequest':
        """Create from dictionary."""
        return cls(text=data.get('text', '').strip())

    def is_valid(self, min_length: int = 10, max_length: int = 5000) -> tuple[bool, Optional[str]]:
        """
        Validate the request.

        Returns:
            (is_valid, error_message)
        """
        if not self.text:
            return False, "Text cannot be empty"
        if len(self.text) < min_length:
            return False, f"Text must be at least {min_length} characters"
        if len(self.text) > max_length:
            return False, f"Text must not exceed {max_length} characters"
        return True, None


@dataclass
class SaveResultRequest:
    """Schema for saving prediction result."""
    text: str
    result: str

    @classmethod
    def from_dict(cls, data: dict) -> 'SaveResultRequest':
        """Create from dictionary."""
        return cls(
            text=data.get('text', '').strip(),
            result=data.get('result', '').strip()
        )

    def is_valid(self) -> tuple[bool, Optional[str]]:
        """Validate the request."""
        if not self.text:
            return False, "Text cannot be empty"
        if not self.result:
            return False, "Result cannot be empty"
        return True, None


@dataclass
class PredictResponse:
    """Schema for prediction response."""
    prediction: str  # REAL, FAKE, or UNVERIFIABLE
    confidence: float  # 0-99
    verified_online: bool
    verified_source: Optional[str] = None
    reason: Optional[str] = None

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        data = {
            'prediction': self.prediction,
            'confidence': self.confidence,
            'verified_online': self.verified_online,
            'verified_source': self.verified_source
        }
        if self.reason:
            data['reason'] = self.reason
        return data


@dataclass
class AnalyticsResponse:
    """Schema for analytics dashboard data."""
    total: int
    real: int
    fake: int
    unverifiable: int
    verified: int
    confidence_scores: List[float]
    latest_queries: List[Dict[str, Any]]

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            'total': self.total,
            'real': self.real,
            'fake': self.fake,
            'unverifiable': self.unverifiable,
            'verified': self.verified,
            'confidence': self.confidence_scores,
            'latest': self.latest_queries
        }


@dataclass
class ErrorResponse:
    """Schema for error responses."""
    error: str
    code: int
    details: Optional[str] = None

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        data = {
            'error': self.error,
            'code': self.code
        }
        if self.details:
            data['details'] = self.details
        return data


# Helper functions for common validations
def validate_prediction(prediction: str) -> bool:
    """Validate prediction label."""
    return prediction in ('REAL', 'FAKE', 'UNVERIFIABLE')


def validate_confidence(confidence: float) -> bool:
    """Validate confidence score."""
    return 0 <= confidence <= 99


def validate_json_request(data: dict, required_fields: List[str]) -> tuple[bool, Optional[str]]:
    """Validate JSON request has required fields."""
    for field in required_fields:
        if field not in data or data[field] is None:
            return False, f"Missing required field: {field}"
    return True, None
