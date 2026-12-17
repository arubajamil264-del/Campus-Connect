"""Service for managing the student's persistent profile in JSON."""

from typing import Any, Optional

from campusconnect.api.schemas import StudentProfileSchema
from campusconnect.models.student import Student
from campusconnect.utils.decorators import clear_all_caches, log_activity


class StudentService:
    """Loads, validates, and persists the student's profile."""

    def __init__(self, storage: Any) -> None:
        self.storage = storage

    def get_profile(self) -> Student:
        """Load the stored student profile or return a clean default profile."""
        default_data = Student().to_dict()
        data = self.storage.load_object(default=default_data)
        if not data:
            return Student()
        try:
            return Student.from_dict(data)
        except (ValueError, TypeError):
            return Student()

    @log_activity
    def save_profile(self, student: Student) -> Student:
        """Validate with Pydantic and persist the student profile."""
        validated = StudentProfileSchema.model_validate(student.to_dict())
        self.storage.save_object(validated.model_dump())
        clear_all_caches()
        return Student.from_dict(validated.model_dump())

    @log_activity
    def update_profile(
        self,
        name: Optional[str] = None,
        email: Optional[str] = None,
        university: Optional[str] = None,
        field_of_study: Optional[str] = None,
        interests: Optional[list[str]] = None,
    ) -> Student:
        """Update one or more fields on the student profile and save to JSON."""
        student = self.get_profile()
        if name is not None:
            student.name = name
        if email is not None:
            student.email = email
        if university is not None:
            student.university = university
        if field_of_study is not None:
            student.field_of_study = field_of_study
        if interests is not None:
            student.interests = interests
        return self.save_profile(student)

    @log_activity
    def add_interest(self, interest: str) -> bool:
        """Add an interest to the student profile and save if newly added."""
        student = self.get_profile()
        added = student.add_interest(interest)
        if added:
            self.save_profile(student)
        return added
