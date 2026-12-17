"""Tests for bookmarks, application tracking, deadlines, search extras, and profile persistence."""

from datetime import date, timedelta

from campusconnect.services.application_service import ApplicationService
from campusconnect.services.reminder_service import ReminderService
from campusconnect.services.search_service import SearchService
from campusconnect.services.student_service import StudentService
from campusconnect.storage.json_storage import JSONStorage


def test_saved_opportunities_prevent_duplicates_and_persist(tmp_path):
    saved_path = tmp_path / "saved.json"
    apps_path = tmp_path / "apps.json"

    service = ApplicationService(JSONStorage(saved_path), JSONStorage(apps_path))
    assert service.save_opportunity(10) is True
    assert service.save_opportunity(10) is False  # Duplicate bookmark prevented
    assert service.save_opportunity(20) is True

    # Reload from disk
    reloaded = ApplicationService(JSONStorage(saved_path), JSONStorage(apps_path))
    assert reloaded.get_saved_opportunity_ids() == [10, 20]

    assert reloaded.remove_saved_opportunity(10) is True
    assert reloaded.remove_saved_opportunity(10) is False
    assert reloaded.get_saved_opportunity_ids() == [20]


def test_application_status_updates_and_persistence(tmp_path):
    saved_path = tmp_path / "saved.json"
    apps_path = tmp_path / "apps.json"

    service = ApplicationService(JSONStorage(saved_path), JSONStorage(apps_path))
    rec1 = service.update_application_status(3, "Interested", notes="Looks promising")
    assert rec1["status"] == "Interested"

    rec2 = service.update_application_status(3, "Applied", notes="Sent application")
    assert rec2["application_id"] == rec1["application_id"]
    assert rec2["status"] == "Applied"

    # Restart simulation
    reloaded = ApplicationService(JSONStorage(saved_path), JSONStorage(apps_path))
    found = reloaded.get_application_for_opportunity(3)
    assert found is not None
    assert found["status"] == "Applied"
    assert found["notes"] == "Sent application"


def test_deadline_manager_buckets_and_invalid_dates():
    today = date(2026, 12, 17)
    opportunities = [
        {"id": 1, "title": "Due Today", "deadline": "2026-12-17"},
        {"id": 2, "title": "Due in 3 Days", "deadline": "2026-12-20"},
        {"id": 3, "title": "Due in 20 Days", "deadline": "2027-01-06"},
        {"id": 4, "title": "Expired", "deadline": "2026-12-10"},
        {"id": 5, "title": "Bad Date", "deadline": "not-a-date"},
    ]

    reminder = ReminderService()
    summary = reminder.get_deadline_summary(opportunities, reference_date=today)

    assert [op["id"] for op in summary["expiring_today"]] == [1]
    assert [op["id"] for op in summary["within_7_days"]] == [1, 2]
    assert [op["id"] for op in summary["upcoming"]] == [1, 2, 3]
    assert [op["id"] for op in summary["expired"]] == [4]
    assert summary["invalid_dates_skipped"] == 1


def test_student_profile_persistence(tmp_path):
    profile_path = tmp_path / "student_profile.json"
    service = StudentService(JSONStorage(profile_path))

    service.update_profile(
        name="Aruba",
        university="UET Peshawar",
        field_of_study="Electrical Engineering",
        email="aruba@example.com",
        interests=["Python", "Robotics"],
    )
    assert service.add_interest("Artificial Intelligence") is True
    assert service.add_interest("python") is False  # Case-insensitive duplicate

    reloaded = StudentService(JSONStorage(profile_path)).get_profile()
    assert reloaded.name == "Aruba"
    assert reloaded.university == "UET Peshawar"
    assert reloaded.field_of_study == "Electrical Engineering"
    assert reloaded.interests == ["Python", "Robotics", "Artificial Intelligence"]


def test_search_title_mode_and_upcoming():
    today = date.today()
    opportunities = [
        {
            "id": 1,
            "title": "Online Python Workshop",
            "description": "Intro",
            "category": "Workshop",
            "location": "Online",
            "is_online": True,
            "deadline": (today + timedelta(days=2)).isoformat(),
        },
        {
            "id": 2,
            "title": "Campus Robotics Fair",
            "description": "Showcase",
            "category": "University Event",
            "location": "Main Hall",
            "is_online": False,
            "deadline": (today - timedelta(days=1)).isoformat(),
        },
    ]

    search = SearchService()
    assert len(search.search_by_title(opportunities, "python")) == 1
    assert len(search.filter_by_mode(opportunities, is_online=True)) == 1
    assert len(search.filter_by_mode(opportunities, is_online=False)) == 1
    assert [op["id"] for op in search.get_upcoming_opportunities(opportunities, reference_date=today)] == [1]
