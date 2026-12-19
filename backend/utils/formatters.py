"""
Response formatting utilities for consistent API responses.
"""

from typing import Dict, List, Any, Optional
from datetime import datetime


def format_prediction_response(
    prediction: str,
    confidence: float,
    verified_online: bool = False,
    verified_source: Optional[str] = None,
    reason: Optional[str] = None
) -> Dict[str, Any]:
    """
    Format prediction response data.

    Args:
        prediction: Label (REAL, FAKE, UNVERIFIABLE)
        confidence: Confidence score (0-99)
        verified_online: Whether verified through web search
        verified_source: URL of verification source
        reason: Optional explanation

    Returns:
        Formatted response dictionary
    """
    response = {
        'prediction': prediction.upper(),
        'confidence': round(confidence, 2),
        'verified_online': bool(verified_online),
        'verified_source': verified_source
    }

    if reason:
        response['reason'] = reason

    return response


def format_analytics_response(
    total: int,
    real: int,
    fake: int,
    unverifiable: int,
    verified: int,
    confidence_scores: List[float],
    latest_queries: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Format analytics dashboard data.

    Args:
        total: Total predictions made
        real: Count of REAL predictions
        fake: Count of FAKE predictions
        unverifiable: Count of UNVERIFIABLE predictions
        verified: Count of verified predictions
        confidence_scores: List of recent confidence scores
        latest_queries: List of latest query records

    Returns:
        Formatted analytics response
    """
    return {
        'total': total,
        'real': real,
        'fake': fake,
        'unverifiable': unverifiable,
        'verified': verified,
        'accuracy_rate': round((real + fake) / total * 100, 2) if total > 0 else 0,
        'confidence': [round(score, 2) for score in confidence_scores],
        'latest': latest_queries
    }


def format_report(
    report_id: int,
    headline: str,
    verdict: str,
    confidence: float,
    created_at: datetime
) -> Dict[str, Any]:
    """
    Format a saved report.

    Args:
        report_id: Report ID
        headline: Report headline
        verdict: REAL or FAKE
        confidence: Confidence score
        created_at: Creation timestamp

    Returns:
        Formatted report dictionary
    """
    return {
        'id': report_id,
        'headline': headline,
        'verdict': verdict.upper(),
        'confidence': round(confidence, 2),
        'created_at': created_at.isoformat() if created_at else None,
        'created_date': created_at.strftime('%Y-%m-%d %H:%M') if created_at else None
    }


def format_query_record(
    query_id: int,
    text: str,
    label: str,
    confidence: float,
    verified: bool,
    verified_source: Optional[str],
    created_at: datetime
) -> Dict[str, Any]:
    """
    Format a query record for display.

    Args:
        query_id: Query ID
        text: Full query text
        label: Prediction label
        confidence: Confidence score
        verified: Whether verified online
        verified_source: URL of verification source
        created_at: Creation timestamp

    Returns:
        Formatted query record
    """
    return {
        'id': query_id,
        'text': text[:100] + ('...' if len(text) > 100 else ''),
        'full_text': text,
        'label': label.upper(),
        'confidence': round(confidence, 2),
        'verified': bool(verified),
        'verified_source': verified_source,
        'created_at': created_at.isoformat() if created_at else None,
        'created_date': created_at.strftime('%Y-%m-%d %H:%M') if created_at else None
    }


def format_error_response(
    error: str,
    error_code: str = 'ERROR',
    status: int = 400,
    details: Optional[str] = None
) -> Dict[str, Any]:
    """
    Format error response.

    Args:
        error: Error message
        error_code: Error code
        status: HTTP status code
        details: Additional error details

    Returns:
        Formatted error response
    """
    response = {
        'error': error,
        'code': error_code,
        'status': status
    }

    if details:
        response['details'] = details

    return response


def format_success_response(message: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Format success response.

    Args:
        message: Success message
        data: Optional data to include

    Returns:
        Formatted success response
    """
    response = {
        'message': message,
        'success': True
    }

    if data:
        response['data'] = data

    return response


def truncate_text(text: str, max_length: int = 100, suffix: str = '...') -> str:
    """
    Truncate text to a maximum length.

    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Text to append if truncated

    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def format_percentage(value: float, decimals: int = 2) -> str:
    """
    Format a value as percentage string.

    Args:
        value: Value to format (0-100)
        decimals: Decimal places

    Returns:
        Formatted percentage string
    """
    return f"{value:.{decimals}f}%"
