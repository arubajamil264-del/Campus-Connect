"""Deadline manager service calculating upcoming, approaching, today, and expired deadlines."""

from datetime import date, timedelta
from typing import Any, Optional

from campusconnect.utils.decorators import log_activity
from campusconnect.utils.generators import upcoming_deadlines_generator
from campusconnect.utils.validators import parse_iso_date


class ReminderService:
    """Categorizes opportunities by registration deadline status using datetime."""

    @log_activity
    def get_upcoming_deadlines(
        self,
        opportunities: list[dict[str, Any]],
        reference_date: Optional[date] = None,
    ) -> list[dict[str, Any]]:
        """Return all opportunities whose valid deadline is today or later, sorted soonest first."""
        results = list(
            upcoming_deadlines_generator(
                opportunities,
                days=None,
                reference_date=reference_date,
            )
        )
        results.sort(key=lambda op: str(op.get("deadline", "")))
        return results

    @log_activity
    def get_approaching_deadlines(
        self,
        opportunities: list[dict[str, Any]],
        days: int = 7,
        reference_date: Optional[date] = None,
    ) -> list[dict[str, Any]]:
        """Return opportunities with deadlines within the next `days` days (default 7)."""
        today = reference_date or date.today()
        limit_date = today + timedelta(days=days)
        approaching: list[dict[str, Any]] = []

        for op in upcoming_deadlines_generator(
            opportunities,
            days=days,
            reference_date=today,
        ):
            parsed = parse_iso_date(str(op.get("deadline", "")))
            if parsed is not None and today <= parsed <= limit_date:
                approaching.append(op)

        approaching.sort(key=lambda op: str(op.get("deadline", "")))
        return approaching

    @log_activity
    def get_expiring_today(
        self,
        opportunities: list[dict[str, Any]],
        reference_date: Optional[date] = None,
    ) -> list[dict[str, Any]]:
        """Return opportunities whose registration deadline is today."""
        today = reference_date or date.today()
        expiring_today: list[dict[str, Any]] = []

        for op in opportunities:
            parsed = parse_iso_date(str(op.get("deadline", "")))
            if parsed is not None and parsed == today:
                expiring_today.append(op)

        return expiring_today

    @log_activity
    def get_expired_opportunities(
        self,
        opportunities: list[dict[str, Any]],
        reference_date: Optional[date] = None,
    ) -> list[dict[str, Any]]:
        """Return opportunities whose valid registration deadline is before today."""
        today = reference_date or date.today()
        expired: list[dict[str, Any]] = []

        for op in opportunities:
            parsed = parse_iso_date(str(op.get("deadline", "")))
            if parsed is not None and parsed < today:
                expired.append(op)

        expired.sort(key=lambda op: str(op.get("deadline", "")), reverse=True)
        return expired

    def get_deadline_summary(
        self,
        opportunities: list[dict[str, Any]],
        reference_date: Optional[date] = None,
    ) -> dict[str, Any]:
        """Return all deadline buckets and count of records with invalid dates."""
        today = reference_date or date.today()
        invalid_count = sum(
            1
            for op in opportunities
            if parse_iso_date(str(op.get("deadline", ""))) is None
        )
        return {
            "upcoming": self.get_upcoming_deadlines(opportunities, reference_date=today),
            "within_7_days": self.get_approaching_deadlines(
                opportunities, days=7, reference_date=today
            ),
            "expiring_today": self.get_expiring_today(opportunities, reference_date=today),
            "expired": self.get_expired_opportunities(opportunities, reference_date=today),
            "invalid_dates_skipped": invalid_count,
        }
