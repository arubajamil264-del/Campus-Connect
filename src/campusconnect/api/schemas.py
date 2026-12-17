"""Pydantic v2 validation schemas for CampusConnect opportunities and external API payloads."""

from datetime import date
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, HttpUrl, field_validator, model_validator

ALLOWED_CATEGORIES: tuple[str, ...] = (
    "Hackathon",
    "Workshop",
    "Internship",
    "Scholarship",
    "Competition",
    "Seminar",
    "University Event",
    "Event",
)


class OpportunitySchema(BaseModel):
    """Validates incoming opportunity dictionaries before storing them."""

    title: str
    description: str = ""
    category: Literal[
        "Hackathon",
        "Workshop",
        "Internship",
        "Scholarship",
        "Competition",
        "Seminar",
        "University Event",
        "Event",
    ]
    organizer: str = "TBD"
    location: str
    is_online: bool = False
    start_date: date
    deadline: date
    registration_url: HttpUrl
    eligibility: str = "Open to all students"
    tags: list[str] = Field(default_factory=list)
    source: str = "Manual"
    record_type: Literal["real", "demo"] = "demo"

    # Optional category-specific metadata
    team_size: Optional[str] = None
    theme: Optional[str] = None
    duration: Optional[str] = None
    skill_level: Optional[str] = None
    required_skill: Optional[str] = None

    @field_validator("title", "location")
    @classmethod
    def validate_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty")
        return cleaned

    @field_validator("organizer", "description", "eligibility", "source")
    @classmethod
    def strip_text_fields(cls, value: str) -> str:
        return value.strip()

    @field_validator("tags", mode="before")
    @classmethod
    def normalize_tags(cls, value: Any) -> list[str]:
        if value is None:
            return []
        if isinstance(value, str):
            return [tag.strip() for tag in value.split(",") if tag.strip()]
        return [str(tag).strip() for tag in value if str(tag).strip()]

    @model_validator(mode="after")
    def validate_dates(self) -> "OpportunitySchema":
        if self.start_date > self.deadline:
            raise ValueError("Start date cannot be after the deadline")
        return self


class StudentProfileSchema(BaseModel):
    """Validates student profile data saved to JSON."""

    student_id: int = 1
    name: str
    email: str = ""
    university: str = ""
    field_of_study: str = ""
    interests: list[str] = Field(default_factory=list)
    saved_opportunities: list[int] = Field(default_factory=list)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Student name cannot be empty")
        return cleaned


class TicketmasterStartDate(BaseModel):
    """Subset of Ticketmaster event dates.start payload."""

    localDate: Optional[str] = None


class TicketmasterDates(BaseModel):
    """Subset of Ticketmaster event dates payload."""

    start: Optional[TicketmasterStartDate] = None


class TicketmasterVenue(BaseModel):
    """Subset of Ticketmaster venue payload."""

    name: Optional[str] = None
    city: Optional[dict[str, Any]] = None
    country: Optional[dict[str, Any]] = None


class TicketmasterEmbedded(BaseModel):
    """Subset of Ticketmaster _embedded venues payload."""

    venues: list[TicketmasterVenue] = Field(default_factory=list)


class TicketmasterEventSchema(BaseModel):
    """Pydantic schema validating individual events from Ticketmaster Discovery API."""

    id: str
    name: str
    url: HttpUrl
    info: Optional[str] = None
    pleaseNote: Optional[str] = None
    dates: Optional[TicketmasterDates] = None
    classifications: list[dict[str, Any]] = Field(default_factory=list)
    embedded: Optional[TicketmasterEmbedded] = Field(default=None, alias="_embedded")


class TicketmasterEmbeddedEvents(BaseModel):
    """Top-level _embedded wrapper in Ticketmaster Discovery API response."""

    events: list[TicketmasterEventSchema] = Field(default_factory=list)


class TicketmasterResponseSchema(BaseModel):
    """Validates the top-level JSON response from Ticketmaster Discovery API."""

    embedded: Optional[TicketmasterEmbeddedEvents] = Field(default=None, alias="_embedded")
