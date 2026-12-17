"""Async external opportunity aggregator client using asyncio.gather()."""

import asyncio
from typing import Any, Optional

from campusconnect.api.providers import (
    DemoCampusProvider,
    OpportunityProvider,
    TicketmasterProvider,
)
from campusconnect.services.opportunity_service import OpportunityService
from campusconnect.utils.decorators import execution_time, log_activity


class ExternalOpportunityClient:
    """Fetches opportunities concurrently from configured OpportunityProvider instances."""

    def __init__(
        self,
        opportunity_service: OpportunityService,
        providers: Optional[list[OpportunityProvider]] = None,
    ) -> None:
        self.opportunity_service = opportunity_service
        self.providers: list[OpportunityProvider] = (
            providers
            if providers is not None
            else [TicketmasterProvider(), DemoCampusProvider()]
        )

    @log_activity
    @execution_time
    async def refresh_opportunities(self) -> dict[str, Any]:
        """Fetch from all providers concurrently with asyncio.gather() and store new records."""
        raw_results = await asyncio.gather(
            *(provider.fetch_opportunities() for provider in self.providers),
            return_exceptions=True,
        )

        fetched_count = 0
        added_count = 0
        skipped_duplicates = 0
        errors: list[str] = []
        provider_statuses: list[str] = []

        for provider, result in zip(self.providers, raw_results):
            if isinstance(result, Exception):
                msg = f"{provider.name}: Error ({result})"
                errors.append(msg)
                provider_statuses.append(msg)
                continue

            provider_statuses.append(f"{provider.name}: {provider.last_status}")
            fetched_count += len(result)

            for item in result:
                try:
                    self.opportunity_service.add_opportunity(item)
                    added_count += 1
                except ValueError as exc:
                    if "Duplicate opportunity" in str(exc):
                        skipped_duplicates += 1
                    else:
                        errors.append(f"{provider.name}: Validation skipped ({exc})")

        return {
            "fetched": fetched_count,
            "added": added_count,
            "skipped_duplicates": skipped_duplicates,
            "errors": errors,
            "provider_statuses": provider_statuses,
        }
