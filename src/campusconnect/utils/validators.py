"""Input validation helpers for dates, URLs, lists, and CLI choices."""

from datetime import date
from urllib.parse import urlparse


def parse_iso_date(value: str) -> date | None:
    """Parse an ISO YYYY-MM-DD date string, returning None if invalid."""
    try:
        return date.fromisoformat(value.strip())
    except (ValueError, AttributeError):
        return None


def is_valid_http_url(url: str) -> bool:
    """Return True if url has an http/https scheme and a network host."""
    try:
        parsed = urlparse(url.strip())
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
    except ValueError:
        return False


def parse_comma_separated_list(raw_text: str) -> list[str]:
    """Split a comma-separated input into unique, non-empty stripped strings."""
    seen: set[str] = set()
    items: list[str] = []
    for part in raw_text.split(","):
        cleaned = part.strip()
        if cleaned and cleaned.lower() not in seen:
            seen.add(cleaned.lower())
            items.append(cleaned)
    return items


def validate_non_empty(text: str, field_name: str = "Value") -> str:
    """Ensure input text is non-empty after stripping whitespace."""
    cleaned = text.strip()
    if not cleaned:
        raise ValueError(f"{field_name} cannot be empty.")
    return cleaned
