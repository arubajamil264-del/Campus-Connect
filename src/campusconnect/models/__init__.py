"""Domain models package for CampusConnect."""

from campusconnect.models.application import ALLOWED_APPLICATION_STATUSES, Application
from campusconnect.models.opportunity import (
    Hackathon,
    Internship,
    Opportunity,
    Workshop,
    create_opportunity_from_dict,
)
from campusconnect.models.student import Student

__all__ = [
    "ALLOWED_APPLICATION_STATUSES",
    "Application",
    "Hackathon",
    "Internship",
    "Opportunity",
    "Student",
    "Workshop",
    "create_opportunity_from_dict",
]
