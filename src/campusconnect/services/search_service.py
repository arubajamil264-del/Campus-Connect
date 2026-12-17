"""Search and filtering service for CampusConnect opportunities."""

from datetime import date, timedelta
from typing import Any, Optional

from campusconnect.utils.decorators import (
    cache_result,
    execution_time,
    log_activity,
)
from campusconnect.utils.generators import filter_opportunities_generator
from campusconnect.utils.validators import parse_iso_date


class SearchService:
    """Provides case-insensitive search and filtering across opportunity lists."""

    @log_activity
    @execution_time
    @cache_result
    def search_by_title(
        self,
        opportunities: list[dict[str, Any]],
        title_query: str,
    ) -> list[dict[str, Any]]:
        """Search opportunities by partial, case-insensitive title match."""
        query = title_query.strip().lower()
        if not query:
            return list(opportunities)
        return [
            op for op in opportunities
            if query in str(op.get("title", "")).lower()
        ]

    @log_activity
    @execution_time
    @cache_result
    def search_by_keyword(
        self,
        opportunities: list[dict[str, Any]],
        keyword: str,
    ) -> list[dict[str, Any]]:
        """Search opportunities by partial case-insensitive match across title, description, tags, and organizer."""
        query = keyword.strip()
        if not query:
            return list(opportunities)
        return list(filter_opportunities_generator(opportunities, keyword=query))

    @log_activity
    @execution_time
    @cache_result
    def filter_by_category(
        self,
        opportunities: list[dict[str, Any]],
        category: str,
    ) -> list[dict[str, Any]]:
        """Return opportunities matching the requested category (case-insensitive)."""
        return list(filter_opportunities_generator(opportunities, category=category))

    @log_activity
    @execution_time
    @cache_result
    def filter_by_location(
        self,
        opportunities: list[dict[str, Any]],
        location: str,
    ) -> list[dict[str, Any]]:
        """Return opportunities whose location contains the given text (case-insensitive)."""
        return list(filter_opportunities_generator(opportunities, location=location))

    @log_activity
    @execution_time
    @cache_result
    def filter_by_mode(
        self,
        opportunities: list[dict[str, Any]],
        is_online: bool,
    ) -> list[dict[str, Any]]:
        """Filter opportunities by online (True) or physical (False) status."""
        return list(filter_opportunities_generator(opportunities, is_online=is_online))

    @log_activity
    @execution_time
    def get_upcoming_opportunities(
        self,
        opportunities: list[dict[str, Any]],
        reference_date: Optional[date] = None,
    ) -> list[dict[str, Any]]:
        """Return all opportunities whose deadline is today or in the future."""
        today = reference_date or date.today()
        upcoming: list[dict[str, Any]] = []
        for opportunity in opportunities:
            deadline = parse_iso_date(str(opportunity.get("deadline", "")))
            if deadline is not None and deadline >= today:
                upcoming.append(opportunity)
        return upcoming

    @log_activity
    @execution_time
    def get_upcoming_deadlines(
        self,
        opportunities: list[dict[str, Any]],
        days: int = 7,
        reference_date: Optional[date] = None,
    ) -> list[dict[str, Any]]:
        """Return opportunities with deadlines between today and today + days (inclusive)."""
        current_date = reference_date or date.today()
        final_date = current_date + timedelta(days=days)
        upcoming_deadlines: list[dict[str, Any]] = []

        for opportunity in opportunities:
            deadline = parse_iso_date(str(opportunity.get("deadline", "")))
            if deadline is not None and current_date <= deadline <= final_date:
                upcoming_deadlines.append(opportunity)

        return upcoming_deadlines

    @log_activity
    @execution_time
    def get_expired_opportunities(
        self,
        opportunities: list[dict[str, Any]],
        reference_date: Optional[date] = None,
    ) -> list[dict[str, Any]]:
        """Return opportunities whose registration deadline is strictly before today."""
        current_date = reference_date or date.today()
        expired_opportunities: list[dict[str, Any]] = []

        for opportunity in opportunities:
            deadline = parse_iso_date(str(opportunity.get("deadline", "")))
            if deadline is not None and deadline < current_date:
                expired_opportunities.append(opportunity)

        return expired_opportunities
