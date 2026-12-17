"""Service for managing bookmarked opportunities and application statuses."""

from typing import Any, Optional

from campusconnect.models.application import Application
from campusconnect.utils.decorators import log_activity


class ApplicationService:
    """Manages saved opportunities and application tracking stored in JSON."""

    def __init__(self, saved_storage: Any, application_storage: Any) -> None:
        self.saved_storage = saved_storage
        self.application_storage = application_storage

    # ------------------------------------------------------------------
    # Saved opportunities (bookmarks)
    # ------------------------------------------------------------------

    @log_activity
    def save_opportunity(self, opportunity_id: int, student_id: int = 1) -> bool:
        """Bookmark an opportunity ID. Returns False if already saved."""
        records = self.saved_storage.load_data()
        for record in records:
            if (
                record.get("opportunity_id") == opportunity_id
                and record.get("student_id", 1) == student_id
            ):
                return False

        records.append(
            {
                "student_id": student_id,
                "opportunity_id": opportunity_id,
            }
        )
        self.saved_storage.save_data(records)
        return True

    @log_activity
    def remove_saved_opportunity(self, opportunity_id: int, student_id: int = 1) -> bool:
        """Remove a saved opportunity bookmark. Returns True if removed."""
        records = self.saved_storage.load_data()
        updated = [
            rec
            for rec in records
            if not (
                rec.get("opportunity_id") == opportunity_id
                and rec.get("student_id", 1) == student_id
            )
        ]
        if len(updated) == len(records):
            return False
        self.saved_storage.save_data(updated)
        return True

    def get_saved_opportunity_ids(self, student_id: int = 1) -> list[int]:
        """Return list of saved opportunity IDs for the student."""
        records = self.saved_storage.load_data()
        return [
            int(rec["opportunity_id"])
            for rec in records
            if rec.get("student_id", 1) == student_id and "opportunity_id" in rec
        ]

    def get_saved_opportunities(
        self,
        all_opportunities: list[dict[str, Any]],
        student_id: int = 1,
    ) -> list[dict[str, Any]]:
        """Resolve saved opportunity IDs to full opportunity records."""
        saved_ids = set(self.get_saved_opportunity_ids(student_id=student_id))
        return [op for op in all_opportunities if op.get("id") in saved_ids]

    # ------------------------------------------------------------------
    # Application tracker
    # ------------------------------------------------------------------

    def _next_application_id(self, records: list[dict[str, Any]]) -> int:
        ids = [
            int(rec["application_id"])
            for rec in records
            if isinstance(rec.get("application_id"), int)
            or str(rec.get("application_id", "")).isdigit()
        ]
        return max(ids) + 1 if ids else 1

    @log_activity
    def update_application_status(
        self,
        opportunity_id: int,
        status: str,
        notes: str = "",
        student_id: int = 1,
    ) -> dict[str, Any]:
        """Create or update an application record linked to an opportunity ID."""
        records = self.application_storage.load_data()

        for index, rec in enumerate(records):
            if (
                rec.get("opportunity_id") == opportunity_id
                and rec.get("student_id", 1) == student_id
            ):
                app = Application.from_dict(rec)
                app.update_status(status, notes=notes if notes else None)
                updated_dict = app.to_dict()
                records[index] = updated_dict
                self.application_storage.save_data(records)
                return updated_dict

        new_app = Application(
            application_id=self._next_application_id(records),
            student_id=student_id,
            opportunity_id=opportunity_id,
            status=status,
            notes=notes,
        )
        new_dict = new_app.to_dict()
        records.append(new_dict)
        self.application_storage.save_data(records)
        return new_dict

    def get_all_applications(self, student_id: int = 1) -> list[dict[str, Any]]:
        """Return all tracked applications for the student."""
        records = self.application_storage.load_data()
        return [rec for rec in records if rec.get("student_id", 1) == student_id]

    def get_application_for_opportunity(
        self,
        opportunity_id: int,
        student_id: int = 1,
    ) -> Optional[dict[str, Any]]:
        """Return the tracked application for a specific opportunity, if any."""
        for rec in self.get_all_applications(student_id=student_id):
            if rec.get("opportunity_id") == opportunity_id:
                return rec
        return None

    def delete_application(self, opportunity_id: int, student_id: int = 1) -> bool:
        """Delete an application entry linked to opportunity_id."""
        records = self.application_storage.load_data()
        updated = [
            rec
            for rec in records
            if not (
                rec.get("opportunity_id") == opportunity_id
                and rec.get("student_id", 1) == student_id
            )
        ]
        if len(updated) == len(records):
            return False
        self.application_storage.save_data(updated)
        return True
