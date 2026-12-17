"""Domain models for CampusConnect opportunities demonstrating inheritance and polymorphism."""

from datetime import date
from typing import Any, Optional


class Opportunity:
    """Base domain model representing a campus or student opportunity."""

    def __init__(
        self,
        id: int,
        title: str,
        description: str = "",
        category: str = "Event",
        organizer: str = "TBD",
        location: str = "Online",
        is_online: bool = False,
        start_date: str = "",
        deadline: str = "",
        registration_url: str = "",
        eligibility: str = "Open to all students",
        tags: Optional[list[str]] = None,
        source: str = "Manual",
        record_type: str = "demo",
    ) -> None:
        self.id = id
        self.title = title
        self.description = description
        self.category = category
        self.organizer = organizer
        self.location = location
        self.is_online = is_online
        self.start_date = start_date
        self.deadline = deadline
        self.registration_url = registration_url
        self.eligibility = eligibility
        self.tags = list(tags) if tags is not None else []
        self.source = source
        self.record_type = record_type

    def days_until_deadline(self, reference_date: Optional[date] = None) -> Optional[int]:
        """Return number of days until deadline, or None if deadline is invalid."""
        if not self.deadline:
            return None
        try:
            deadline_date = date.fromisoformat(str(self.deadline))
        except ValueError:
            return None
        today = reference_date or date.today()
        return (deadline_date - today).days

    def is_expired(self, reference_date: Optional[date] = None) -> bool:
        """Return True if the opportunity deadline has passed."""
        days = self.days_until_deadline(reference_date)
        return days is not None and days < 0

    def get_details(self) -> str:
        """Return a formatted multi-line description of this opportunity (polymorphic method)."""
        mode = "Online" if self.is_online else "Physical"
        tags_text = ", ".join(self.tags) if self.tags else "None"
        return (
            f"[{self.id}] {self.title} ({self.category})\n"
            f"  Organizer   : {self.organizer}\n"
            f"  Location    : {self.location} ({mode})\n"
            f"  Start Date  : {self.start_date}\n"
            f"  Deadline    : {self.deadline}\n"
            f"  Eligibility : {self.eligibility}\n"
            f"  Tags        : {tags_text}\n"
            f"  Source      : {self.source} [{self.record_type}]\n"
            f"  Register    : {self.registration_url}\n"
            f"  Description : {self.description}"
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert the opportunity object to a JSON-serializable dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "organizer": self.organizer,
            "location": self.location,
            "is_online": self.is_online,
            "start_date": self.start_date,
            "deadline": self.deadline,
            "registration_url": self.registration_url,
            "eligibility": self.eligibility,
            "tags": list(self.tags),
            "source": self.source,
            "record_type": self.record_type,
        }


class Hackathon(Opportunity):
    """Opportunity subclass for hackathons with team size and theme."""

    def __init__(
        self,
        id: int,
        title: str,
        description: str = "",
        category: str = "Hackathon",
        organizer: str = "TBD",
        location: str = "Online",
        is_online: bool = False,
        start_date: str = "",
        deadline: str = "",
        registration_url: str = "",
        eligibility: str = "Open to all students",
        tags: Optional[list[str]] = None,
        source: str = "Manual",
        record_type: str = "demo",
        team_size: str = "1-4 members",
        theme: str = "Open Innovation",
    ) -> None:
        super().__init__(
            id=id,
            title=title,
            description=description,
            category=category,
            organizer=organizer,
            location=location,
            is_online=is_online,
            start_date=start_date,
            deadline=deadline,
            registration_url=registration_url,
            eligibility=eligibility,
            tags=tags,
            source=source,
            record_type=record_type,
        )
        self.team_size = team_size
        self.theme = theme

    def get_details(self) -> str:
        """Return hackathon-specific details extending the base class output."""
        base = super().get_details()
        return (
            f"{base}\n"
            f"  Team Size   : {self.team_size}\n"
            f"  Theme       : {self.theme}"
        )

    def to_dict(self) -> dict[str, Any]:
        data = super().to_dict()
        data["team_size"] = self.team_size
        data["theme"] = self.theme
        return data


class Workshop(Opportunity):
    """Opportunity subclass for hands-on workshops with duration and skill level."""

    def __init__(
        self,
        id: int,
        title: str,
        description: str = "",
        category: str = "Workshop",
        organizer: str = "TBD",
        location: str = "Online",
        is_online: bool = False,
        start_date: str = "",
        deadline: str = "",
        registration_url: str = "",
        eligibility: str = "Open to all students",
        tags: Optional[list[str]] = None,
        source: str = "Manual",
        record_type: str = "demo",
        duration: str = "2 hours",
        skill_level: str = "Beginner",
    ) -> None:
        super().__init__(
            id=id,
            title=title,
            description=description,
            category=category,
            organizer=organizer,
            location=location,
            is_online=is_online,
            start_date=start_date,
            deadline=deadline,
            registration_url=registration_url,
            eligibility=eligibility,
            tags=tags,
            source=source,
            record_type=record_type,
        )
        self.duration = duration
        self.skill_level = skill_level

    def get_details(self) -> str:
        """Return workshop-specific details extending the base class output."""
        base = super().get_details()
        return (
            f"{base}\n"
            f"  Duration    : {self.duration}\n"
            f"  Skill Level : {self.skill_level}"
        )

    def to_dict(self) -> dict[str, Any]:
        data = super().to_dict()
        data["duration"] = self.duration
        data["skill_level"] = self.skill_level
        return data


class Internship(Opportunity):
    """Opportunity subclass for internships with duration and required skills."""

    def __init__(
        self,
        id: int,
        title: str,
        description: str = "",
        category: str = "Internship",
        organizer: str = "TBD",
        location: str = "Online",
        is_online: bool = False,
        start_date: str = "",
        deadline: str = "",
        registration_url: str = "",
        eligibility: str = "Open to all students",
        tags: Optional[list[str]] = None,
        source: str = "Manual",
        record_type: str = "demo",
        duration: str = "8-12 weeks",
        required_skill: str = "Python",
    ) -> None:
        super().__init__(
            id=id,
            title=title,
            description=description,
            category=category,
            organizer=organizer,
            location=location,
            is_online=is_online,
            start_date=start_date,
            deadline=deadline,
            registration_url=registration_url,
            eligibility=eligibility,
            tags=tags,
            source=source,
            record_type=record_type,
        )
        self.duration = duration
        self.required_skill = required_skill

    def get_details(self) -> str:
        """Return internship-specific details extending the base class output."""
        base = super().get_details()
        return (
            f"{base}\n"
            f"  Duration    : {self.duration}\n"
            f"  Req. Skill  : {self.required_skill}"
        )

    def to_dict(self) -> dict[str, Any]:
        data = super().to_dict()
        data["duration"] = self.duration
        data["required_skill"] = self.required_skill
        return data


def create_opportunity_from_dict(data: dict[str, Any]) -> Opportunity:
    """Instantiate the appropriate Opportunity subclass based on its category."""
    category = str(data.get("category", "Event")).strip()
    common_kwargs: dict[str, Any] = {
        "id": data.get("id", 0),
        "title": data.get("title", "Untitled"),
        "description": data.get("description", ""),
        "category": category,
        "organizer": data.get("organizer", "TBD"),
        "location": data.get("location", "Online"),
        "is_online": bool(data.get("is_online", False)),
        "start_date": str(data.get("start_date", "")),
        "deadline": str(data.get("deadline", "")),
        "registration_url": str(data.get("registration_url", "")),
        "eligibility": data.get("eligibility", "Open to all students"),
        "tags": list(data.get("tags", [])),
        "source": data.get("source", "Manual"),
        "record_type": data.get("record_type", "demo"),
    }

    if category.lower() == "hackathon":
        return Hackathon(
            **common_kwargs,
            team_size=data.get("team_size") or "1-4 members",
            theme=data.get("theme") or "Open Innovation",
        )
    if category.lower() == "workshop":
        return Workshop(
            **common_kwargs,
            duration=data.get("duration") or "2 hours",
            skill_level=data.get("skill_level") or "Beginner",
        )
    if category.lower() == "internship":
        return Internship(
            **common_kwargs,
            duration=data.get("duration") or "8-12 weeks",
            required_skill=data.get("required_skill") or "General",
        )
    return Opportunity(**common_kwargs)
