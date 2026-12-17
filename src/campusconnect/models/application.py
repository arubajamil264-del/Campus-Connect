"""Application domain model tracking a student's progress on an opportunity."""

from datetime import datetime
from typing import Any, Optional

ALLOWED_APPLICATION_STATUSES: tuple[str, ...] = (
    "Interested",
    "Applied",
    "Registered",
    "Selected",
    "Rejected",
)


class Application:
    """Represents a tracked student application linked to an opportunity ID."""

    def __init__(
        self,
        application_id: int,
        student_id: int,
        opportunity_id: int,
        status: str = "Interested",
        notes: str = "",
        updated_at: Optional[str] = None,
    ) -> None:
        self.__application_id = application_id
        self.__student_id = student_id
        self.__opportunity_id = opportunity_id
        self.__status = "Interested"
        self.status = status  # Validate through property setter
        self.__notes = notes.strip()
        self.__updated_at = updated_at or datetime.now().strftime("%Y-%m-%d %H:%M")

    @property
    def application_id(self) -> int:
        return self.__application_id

    @property
    def student_id(self) -> int:
        return self.__student_id

    @property
    def opportunity_id(self) -> int:
        return self.__opportunity_id

    @property
    def status(self) -> str:
        return self.__status

    @status.setter
    def status(self, new_status: str) -> None:
        cleaned = new_status.strip().title()
        if cleaned not in ALLOWED_APPLICATION_STATUSES:
            allowed = ", ".join(ALLOWED_APPLICATION_STATUSES)
            raise ValueError(f"Invalid status '{new_status}'. Choose from: {allowed}")
        self.__status = cleaned
        self.__updated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    @property
    def notes(self) -> str:
        return self.__notes

    @notes.setter
    def notes(self, value: str) -> None:
        self.__notes = value.strip()
        self.__updated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    @property
    def updated_at(self) -> str:
        return self.__updated_at

    def update_status(self, new_status: str, notes: Optional[str] = None) -> None:
        """Update the application status and optional notes."""
        self.status = new_status
        if notes is not None:
            self.notes = notes

    def get_application_details(self) -> str:
        """Return a readable summary of the application status."""
        base = (
            f"Application #{self.__application_id} | "
            f"Opportunity ID: {self.__opportunity_id} | "
            f"Status: {self.__status} | Updated: {self.__updated_at}"
        )
        if self.__notes:
            return f"{base} | Notes: {self.__notes}"
        return base

    def to_dict(self) -> dict[str, Any]:
        """Serialize application record to dictionary for JSON storage."""
        return {
            "application_id": self.__application_id,
            "student_id": self.__student_id,
            "opportunity_id": self.__opportunity_id,
            "status": self.__status,
            "notes": self.__notes,
            "updated_at": self.__updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Application":
        """Reconstruct an Application object from a dictionary."""
        return cls(
            application_id=int(data["application_id"]),
            student_id=int(data.get("student_id", 1)),
            opportunity_id=int(data["opportunity_id"]),
            status=str(data.get("status", "Interested")),
            notes=str(data.get("notes", "")),
            updated_at=data.get("updated_at"),
        )
