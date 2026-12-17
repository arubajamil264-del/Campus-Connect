"""Generator functions for lazily streaming and filtering opportunities."""

from datetime import date, timedelta
from typing import Any, Iterator, Optional


def generate_opportunities(
    opportunities: list[dict[str, Any]],
) -> Iterator[dict[str, Any]]:
    """Yield opportunities one at a time without creating intermediate copies."""
    for opportunity in opportunities:
        yield opportunity


def upcoming_deadlines_generator(
    opportunities: list[dict[str, Any]],
    days: Optional[int] = 7,
    reference_date: Optional[date] = None,
) -> Iterator[dict[str, Any]]:
    """Yield opportunities whose valid deadlines fall within the upcoming window."""
    today = reference_date or date.today()
    limit_date = today + timedelta(days=days) if days is not None else None

    for opportunity in opportunities:
        raw_deadline = opportunity.get("deadline")
        if not raw_deadline:
            continue
        try:
            deadline = date.fromisoformat(str(raw_deadline))
        except ValueError:
            continue

        if deadline >= today and (limit_date is None or deadline <= limit_date):
            yield opportunity


def filter_opportunities_generator(
    opportunities: list[dict[str, Any]],
    keyword: Optional[str] = None,
    category: Optional[str] = None,
    location: Optional[str] = None,
    is_online: Optional[bool] = None,
) -> Iterator[dict[str, Any]]:
    """Yield opportunities matching all provided filter criteria."""
    kw = keyword.strip().lower() if keyword else None
    cat = category.strip().lower() if category else None
    loc = location.strip().lower() if location else None

    for opportunity in opportunities:
        if cat and str(opportunity.get("category", "")).lower() != cat:
            continue
        if loc and loc not in str(opportunity.get("location", "")).lower():
            continue
        if is_online is not None and bool(opportunity.get("is_online", False)) != is_online:
            continue
        if kw:
            tags_text = " ".join(str(tag) for tag in opportunity.get("tags", []))
            searchable = " ".join(
                [
                    str(opportunity.get("title", "")),
                    str(opportunity.get("description", "")),
                    str(opportunity.get("organizer", "")),
                    tags_text,
                ]
            ).lower()
            if kw not in searchable:
                continue
        yield opportunity
