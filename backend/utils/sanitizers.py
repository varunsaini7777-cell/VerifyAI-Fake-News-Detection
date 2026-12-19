"""
Security and sanitization utilities for the Fake News Detection application.
Prevents XSS, injection attacks, and other security issues.
"""

import html
import re
from typing import Optional


def escape_html(text: str) -> str:
    """
    Escape HTML special characters to prevent XSS attacks.

    Args:
        text: Text to escape

    Returns:
        Escaped text safe for HTML
    """
    return html.escape(text)


def escape_js(text: str) -> str:
    """
    Escape text for safe use in JavaScript strings.

    Args:
        text: Text to escape

    Returns:
        Escaped text safe for JavaScript
    """
    # Escape special characters that could break JavaScript strings
    replacements = {
        '\\': '\\\\',
        '"': '\\"',
        "'": "\\'",
        '\n': '\\n',
        '\r': '\\r',
        '\t': '\\t',
        '</': '<\\/',
        '<!--': '\\x3c!--',
        '-->': '--\\x3e'
    }

    result = text
    for char, replacement in replacements.items():
        result = result.replace(char, replacement)

    return result


def sanitize_user_input(text: str, max_length: int = 5000) -> str:
    """
    Sanitize user input text.

    Args:
        text: Raw user input
        max_length: Maximum allowed length

    Returns:
        Sanitized text
    """
    if not isinstance(text, str):
        return ''

    # Remove control characters
    text = ''.join(char for char in text if char.isprintable() or char.isspace())

    # Trim whitespace
    text = text.strip()

    # Limit length
    if len(text) > max_length:
        text = text[:max_length]

    return text


def sanitize_output(text: str, for_html: bool = True, for_js: bool = False) -> str:
    """
    Sanitize text for safe output.

    Args:
        text: Text to sanitize
        for_html: Escape for HTML context
        for_js: Escape for JavaScript context

    Returns:
        Sanitized text
    """
    if not isinstance(text, str):
        return ''

    if for_js:
        return escape_js(text)

    if for_html:
        return escape_html(text)

    return text


def sanitize_url(url: str) -> Optional[str]:
    """
    Validate and sanitize a URL.

    Args:
        url: URL to sanitize

    Returns:
        Sanitized URL or None if invalid
    """
    if not isinstance(url, str):
        return None

    url = url.strip()

    # Check protocol
    if not url.startswith(('http://', 'https://')):
        return None

    # Basic URL validation
    if len(url) > 2048:
        return None

    # No control characters
    if any(ord(char) < 32 for char in url):
        return None

    return url


def sanitize_email(email: str) -> Optional[str]:
    """
    Validate and sanitize an email address.

    Args:
        email: Email to sanitize

    Returns:
        Sanitized email or None if invalid
    """
    if not isinstance(email, str):
        return None

    email = email.strip().lower()

    # Basic email pattern
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    if not re.match(pattern, email):
        return None

    if len(email) > 254:
        return None

    return email


def remove_dangerous_patterns(text: str) -> str:
    """
    Remove patterns that might indicate injection attacks.

    Args:
        text: Text to clean

    Returns:
        Cleaned text
    """
    if not isinstance(text, str):
        return ''

    # Remove SQL-like patterns (basic)
    dangerous_patterns = [
        r"(?i)(DROP|DELETE|INSERT|UPDATE|CREATE|ALTER|EXEC|SELECT).*?FROM",
        r"(?i)<script[^>]*>.*?</script>",
        r"(?i)on\w+\s*=",  # Event handlers
        r"javascript:",
        r"data:text/html",
    ]

    result = text
    for pattern in dangerous_patterns:
        result = re.sub(pattern, '', result)

    return result


def is_safe_text(text: str) -> bool:
    """
    Check if text appears safe (no obvious malicious patterns).

    Args:
        text: Text to check

    Returns:
        True if text appears safe
    """
    if not isinstance(text, str):
        return False

    # Check for suspicious patterns
    suspicious_patterns = [
        r"<script",
        r"javascript:",
        r"on\w+\s*=",
        r"DROP\s+TABLE",
        r"DELETE\s+FROM",
        r"INSERT\s+INTO",
    ]

    for pattern in suspicious_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return False

    return True


def strip_html_tags(text: str) -> str:
    """
    Remove HTML tags from text.

    Args:
        text: Text containing HTML

    Returns:
        Text without HTML tags
    """
    if not isinstance(text, str):
        return ''

    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)

    # Decode HTML entities
    text = html.unescape(text)

    return text
