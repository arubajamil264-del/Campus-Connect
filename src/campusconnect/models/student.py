"""Student domain model demonstrating encapsulation with private attributes and properties."""

from typing import Any, Optional


class Student:
    """Represents a university student profile and their saved interests/bookmarks."""

    def __init__(
        self,
        student_id: int = 1,
        name: str = "Student",
        email: str = "",
        university: str = "",
        field_of_study: str = "",
        interests: Optional[list[str]] = None,
        saved_opportunities: Optional[list[int]] = None,
    ) -> None:
        self.__student_id = student_id
        self.__name = name.strip() or "Student"
        self.__email = email.strip()
        self.__university = university.strip()
        self.__field_of_study = field_of_study.strip()
        self.__interests: list[str] = self._normalize_list(interests or [])
        self.__saved_opportunities: list[int] = list(dict.fromkeys(saved_opportunities or []))

    @staticmethod
    def _normalize_list(items: list[str]) -> list[str]:
        """Strip whitespace, remove empties, and preserve unique order."""
        seen: set[str] = set()
        normalized: list[str] = []
        for item in items:
            cleaned = item.strip()
            if cleaned and cleaned.lower() not in seen:
                seen.add(cleaned.lower())
                normalized.append(cleaned)
        return normalized

    @property
    def student_id(self) -> int:
        return self.__student_id

    @property
    def name(self) -> str:
        return self.__name

    @name.setter
    def name(self, value: str) -> None:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Student name cannot be empty.")
        self.__name = cleaned

    @property
    def email(self) -> str:
        return self.__email

    @email.setter
    def email(self, new_email: str) -> None:
        cleaned = new_email.strip()
        if cleaned and ("@" not in cleaned or "." not in cleaned.split("@")[-1]):
            raise ValueError("Invalid email address. Please include '@' and a domain.")
        self.__email = cleaned

    @property
    def university(self) -> str:
        return self.__university

    @university.setter
    def university(self, value: str) -> None:
        self.__university = value.strip()

    @property
    def field_of_study(self) -> str:
        return self.__field_of_study

    @field_of_study.setter
    def field_of_study(self, value: str) -> None:
        self.__field_of_study = value.strip()

    @property
    def interests(self) -> list[str]:
        return list(self.__interests)

    @interests.setter
    def interests(self, values: list[str]) -> None:
        self.__interests = self._normalize_list(values)

    def add_interest(self, interest: str) -> bool:
        """Add an interest if not already present. Returns True if added."""
        cleaned = interest.strip()
        if not cleaned:
            return False
        if cleaned.lower() in {item.lower() for item in self.__interests}:
            return False
        self.__interests.append(cleaned)
        return True

    @property
    def saved_opportunities(self) -> list[int]:
        return list(self.__saved_opportunities)

    def save_opportunity(self, opportunity_id: int) -> bool:
        """Bookmark an opportunity ID without allowing duplicates."""
        if opportunity_id in self.__saved_opportunities:
            return False
        self.__saved_opportunities.append(opportunity_id)
        return True

    def remove_saved_opportunity(self, opportunity_id: int) -> bool:
        """Remove a bookmarked opportunity ID if present."""
        if opportunity_id not in self.__saved_opportunities:
            return False
        self.__saved_opportunities.remove(opportunity_id)
        return True

    def to_dict(self) -> dict[str, Any]:
        """Serialize student profile to a dictionary for JSON persistence."""
        return {
            "student_id": self.__student_id,
            "name": self.__name,
            "email": self.__email,
            "university": self.__university,
            "field_of_study": self.__field_of_study,
            "interests": list(self.__interests),
            "saved_opportunities": list(self.__saved_opportunities),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Student":
        """Create a Student instance from a dictionary."""
        return cls(
            student_id=int(data.get("student_id", 1)),
            name=str(data.get("name", "Student")),
            email=str(data.get("email", "")),
            university=str(data.get("university", "")),
            field_of_study=str(data.get("field_of_study", "")),
            interests=list(data.get("interests", [])),
            saved_opportunities=[int(x) for x in data.get("saved_opportunities", [])],
        )
