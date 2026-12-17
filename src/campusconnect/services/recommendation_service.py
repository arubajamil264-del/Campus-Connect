"""Keyword-based personalized recommendation service (no ML required)."""

from datetime import date
from typing import Any, Optional

from campusconnect.utils.decorators import (
    cache_result,
    execution_time,
    log_activity,
)
from campusconnect.utils.validators import parse_iso_date


class RecommendationService:
    """Scores and ranks opportunities based on student interests."""

    @log_activity
    @execution_time
    @cache_result
    def recommend_opportunities(
        self,
        opportunities: list[dict[str, Any]],
        interests: list[str],
        include_expired: bool = False,
        limit: Optional[int] = None,
        reference_date: Optional[date] = None,
    ) -> list[dict[str, Any]]:
        """Recommend opportunities matched to student interests using keyword scoring.

        Scoring weights per matched interest:
          - Title match: +3
          - Tag match: +2
          - Description or category match: +1
        """
        cleaned_interests = [item.strip() for item in interests if item.strip()]
        if not cleaned_interests:
            return []

        today = reference_date or date.today()
        scored_results: list[dict[str, Any]] = []

        for opp in opportunities:
            if not include_expired:
                deadline = parse_iso_date(str(opp.get("deadline", "")))
                if deadline is not None and deadline < today:
                    continue

            title_text = str(opp.get("title", "")).lower()
            desc_text = str(opp.get("description", "")).lower()
            category_text = str(opp.get("category", "")).lower()
            tags_lower = [str(tag).lower() for tag in opp.get("tags", [])]

            score = 0
            matched_interests: list[str] = []

            for interest in cleaned_interests:
                needle = interest.lower()
                interest_score = 0

                if needle in title_text:
                    interest_score += 3
                if any(needle in tag or tag in needle for tag in tags_lower):
                    interest_score += 2
                if needle in desc_text or needle in category_text:
                    interest_score += 1

                if interest_score > 0:
                    score += interest_score
                    matched_interests.append(interest)

            if score > 0:
                scored_results.append(
                    {
                        "opportunity": opp,
                        "score": score,
                        "matched_interests": matched_interests,
                    }
                )

        # Rank by highest score first, then nearest deadline
        scored_results.sort(
            key=lambda item: (
                -item["score"],
                str(item["opportunity"].get("deadline", "9999-12-31")),
            )
        )

        if limit is not None and limit > 0:
            return scored_results[:limit]
        return scored_results
