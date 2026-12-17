"""Tests for CampusConnect OOP domain models."""

import pytest

from campusconnect.models import (
    Application,
    Hackathon,
    Internship,
    Opportunity,
    Student,
    Workshop,
    create_opportunity_from_dict,
)


def test_opportunity_subclasses_inheritance_and_polymorphism():
    base = Opportunity(
        id=1,
        title="Campus Seminar",
        description="Intro talk",
        category="Seminar",
        organizer="CS Dept",
        location="Hall A",
        is_online=False,
        start_date="2026-12-20",
        deadline="2026-12-21",
        registration_url="https://example.com/seminar",
    )
    hackathon = Hackathon(
        id=2,
        title="AI Hack",
        description="Build AI",
        team_size="2-4 members",
        theme="Smart Campus",
    )
    workshop = Workshop(
        id=3,
        title="Python 101",
        description="Hands-on Python",
        duration="3 hours",
        skill_level="Beginner",
    )
    internship = Internship(
        id=4,
        title="Backend Intern",
        description="API team",
        duration="10 weeks",
        required_skill="Python & SQL",
    )

    assert isinstance(hackathon, Opportunity)
    assert isinstance(workshop, Opportunity)
    assert isinstance(internship, Opportunity)

    assert "Team Size" not in base.get_details()
    assert "Team Size   : 2-4 members" in hackathon.get_details()
    assert "Theme       : Smart Campus" in hackathon.get_details()
    assert "Duration    : 3 hours" in workshop.get_details()
    assert "Skill Level : Beginner" in workshop.get_details()
    assert "Req. Skill  : Python & SQL" in internship.get_details()


def test_create_opportunity_from_dict_factory():
    hack = create_opportunity_from_dict({"id": 1, "title": "Hack", "category": "Hackathon"})
    work = create_opportunity_from_dict({"id": 2, "title": "Work", "category": "Workshop"})
    intern = create_opportunity_from_dict({"id": 3, "title": "Intern", "category": "Internship"})
    other = create_opportunity_from_dict({"id": 4, "title": "Talk", "category": "Seminar"})

    assert isinstance(hack, Hackathon)
    assert isinstance(work, Workshop)
    assert isinstance(intern, Internship)
    assert type(other) is Opportunity


def test_student_encapsulation_and_bookmarks():
    student = Student(
        student_id=1,
        name="Aruba",
        email="aruba@example.com",
        university="UET",
        field_of_study="Computer Science",
        interests=["Python", "python", "AI"],
    )

    assert student.interests == ["Python", "AI"]
    assert student.save_opportunity(10) is True
    assert student.save_opportunity(10) is False  # Duplicate prevented
    assert student.saved_opportunities == [10]
    assert student.remove_saved_opportunity(10) is True
    assert student.saved_opportunities == []

    with pytest.raises(ValueError):
        student.email = "invalid-email"

    with pytest.raises(ValueError):
        student.name = "   "


def test_application_encapsulation_and_status_validation():
    app = Application(application_id=1, student_id=1, opportunity_id=5, status="Interested")
    assert app.status == "Interested"

    app.update_status("applied", notes="Submitted CV")
    assert app.status == "Applied"
    assert app.notes == "Submitted CV"
    assert "Status: Applied" in app.get_application_details()

    with pytest.raises(ValueError):
        app.status = "Waitlisted"
