"""
Input validation utilities for the Fake News Detection application.
"""

from typing import Tuple, Optional
import re


def validate_input_text(text: str, min_length: int = 10, max_length: int = 5000) -> Tuple[bool, Optional[str]]:
    """
    Validate user input text.

    Args:
        text: Input text to validate
        min_length: Minimum allowed length
        max_length: Maximum allowed length

    Returns:
        (is_valid, error_message)
    """
    if not text or not isinstance(text, str):
        return False, "Text must be a non-empty string"

    text = text.strip()

    if len(text) < min_length:
        return False, f"Text must be at least {min_length} characters long"

    if len(text) > max_length:
        return False, f"Text must not exceed {max_length} characters"

    # Check for valid characters (no control characters or excessive special chars)
    if not text.isprintable() and not any(c.isspace() for c in text):
        return False, "Text contains invalid characters"

    return True, None


def validate_confidence_score(score: float, min_val: float = 0, max_val: float = 99) -> Tuple[bool, Optional[str]]:
    """
    Validate a confidence score.

    Args:
        score: Confidence score to validate
        min_val: Minimum allowed value
        max_val: Maximum allowed value

    Returns:
        (is_valid, error_message)
    """
    if not isinstance(score, (int, float)):
        return False, "Confidence score must be a number"

    if score < min_val or score > max_val:
        return False, f"Confidence score must be between {min_val} and {max_val}"

    return True, None


def validate_prediction_label(label: str) -> Tuple[bool, Optional[str]]:
    """
    Validate a prediction label.

    Args:
        label: Prediction label to validate

    Returns:
        (is_valid, error_message)
    """
    valid_labels = ('REAL', 'FAKE', 'UNVERIFIABLE')

    if not isinstance(label, str):
        return False, "Label must be a string"

    if label.upper() not in valid_labels:
        return False, f"Label must be one of: {', '.join(valid_labels)}"

    return True, None


def validate_email(email: str) -> Tuple[bool, Optional[str]]:
    """
    Validate an email address.

    Args:
        email: Email address to validate

    Returns:
        (is_valid, error_message)
    """
    if not isinstance(email, str):
        return False, "Email must be a string"

    # Simple email validation regex
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    if not re.match(pattern, email):
        return False, "Invalid email address format"

    if len(email) > 254:
        return False, "Email address is too long"

    return True, None


def validate_url(url: str) -> Tuple[bool, Optional[str]]:
    """
    Validate a URL.

    Args:
        url: URL to validate

    Returns:
        (is_valid, error_message)
    """
    if not isinstance(url, str):
        return False, "URL must be a string"

    # Simple URL validation regex
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'

    if not re.match(pattern, url):
        return False, "Invalid URL format"

    if len(url) > 2048:
        return False, "URL is too long"

    return True, None


def validate_json_data(data: dict, required_fields: list) -> Tuple[bool, Optional[str]]:
    """
    Validate JSON data has required fields.

    Args:
        data: Dictionary to validate
        required_fields: List of required field names

    Returns:
        (is_valid, error_message)
    """
    if not isinstance(data, dict):
        return False, "Data must be a dictionary"

    for field in required_fields:
        if field not in data:
            return False, f"Missing required field: '{field}'"

        if data[field] is None:
            return False, f"Required field '{field}' cannot be null"

    return True, None
