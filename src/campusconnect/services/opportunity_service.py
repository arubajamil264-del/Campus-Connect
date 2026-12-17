"""Service layer for managing CampusConnect opportunities (CRUD, validation, deduplication)."""

from typing import Any, Iterator, Optional

from pydantic import ValidationError

from campusconnect.api.schemas import OpportunitySchema
from campusconnect.models.opportunity import Opportunity, create_opportunity_from_dict
from campusconnect.utils.decorators import (
    clear_all_caches,
    execution_time,
    log_activity,
)
from campusconnect.utils.generators import generate_opportunities


class OpportunityService:
    """Provides validated CRUD operations for opportunities backed by JSON storage."""

    def __init__(self, storage: Any) -> None:
        self.storage = storage

    def validate_data(self, data: dict[str, Any]) -> dict[str, Any]:
        """Validate opportunity fields with Pydantic v2 and return a JSON-ready dict."""
        try:
            opportunity = OpportunitySchema.model_validate(data)
            return opportunity.model_dump(mode="json")
        except ValidationError as exc:
            raise ValueError(f"Validation error: {exc}") from exc

    def generate_id(self) -> int:
        """Generate the next sequential integer ID."""
        opportunities = self.storage.load_data()
        numeric_ids = [
            int(op["id"])
            for op in opportunities
            if isinstance(op.get("id"), int) or str(op.get("id", "")).isdigit()
        ]
        if not numeric_ids:
            return 1
        return max(numeric_ids) + 1

    def is_duplicate(
        self,
        data: dict[str, Any],
        exclude_id: Optional[int] = None,
    ) -> bool:
        """Return True if an opportunity with the same title, organizer, and start_date exists."""
        title = str(data.get("title", "")).strip().lower()
        organizer = str(data.get("organizer", "TBD")).strip().lower()
        start_date = str(data.get("start_date", "")).strip()

        for existing in self.storage.load_data():
            if exclude_id is not None and existing.get("id") == exclude_id:
                continue
            existing_title = str(existing.get("title", "")).strip().lower()
            existing_org = str(existing.get("organizer", "TBD")).strip().lower()
            existing_start = str(existing.get("start_date", "")).strip()
            if existing_title == title and existing_org == organizer and existing_start == start_date:
                return True
        return False

    @log_activity
    @execution_time
    def add_opportunity(self, data: dict[str, Any]) -> dict[str, Any]:
        """Validate and store a new opportunity, preventing duplicates."""
        validated_data = self.validate_data(data)
        if self.is_duplicate(validated_data):
            raise ValueError(
                f"Duplicate opportunity: '{validated_data['title']}' already exists."
            )
        validated_data["id"] = self.generate_id()
        self.storage.add_record(validated_data)
        clear_all_caches()
        return validated_data

    @log_activity
    @execution_time
    def update_opportunity(
        self,
        opportunity_id: int,
        updates: dict[str, Any],
    ) -> Optional[dict[str, Any]]:
        """Update an existing opportunity after validating the merged payload."""
        opportunities = self.storage.load_data()
        for index, existing in enumerate(opportunities):
            if existing.get("id") == opportunity_id:
                merged = dict(existing)
                merged.update(updates)
                validated = self.validate_data(merged)
                if self.is_duplicate(validated, exclude_id=opportunity_id):
                    raise ValueError(
                        f"Duplicate opportunity: '{validated['title']}' already exists."
                    )
                validated["id"] = opportunity_id
                opportunities[index] = validated
                self.storage.save_data(opportunities)
                clear_all_caches()
                return validated
        return None

    @log_activity
    @execution_time
    def get_all_opportunities(self) -> list[dict[str, Any]]:
        """Return all stored opportunities."""
        return self.storage.load_data()

    def get_opportunity_by_id(self, id: int) -> Optional[dict[str, Any]]:
        """Find a single opportunity dictionary by its ID."""
        for op in self.storage.load_data():
            if op.get("id") == id:
                return op
        return None

    def get_opportunity_model(self, opportunity_id: int) -> Optional[Opportunity]:
        """Return the polymorphic Opportunity subclass instance for an ID."""
        record = self.get_opportunity_by_id(opportunity_id)
        if record is None:
            return None
        return create_opportunity_from_dict(record)

    @log_activity
    @execution_time
    def delete_opportunity(self, id: int) -> bool:
        """Delete an opportunity by ID. Returns True if removed."""
        opportunities = self.storage.load_data()
        updated_opportunities = [op for op in opportunities if op.get("id") != id]
        deleted = len(updated_opportunities) != len(opportunities)
        if deleted:
            self.storage.save_data(updated_opportunities)
            clear_all_caches()
        return deleted

    def iter_opportunities(self) -> Iterator[dict[str, Any]]:
        """Yield opportunities lazily using a generator."""
        opportunities = self.storage.load_data()
        return generate_opportunities(opportunities)
