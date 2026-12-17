"""Tests for keyword-based recommendation matching and cache invalidation."""

from datetime import date, timedelta

from campusconnect.services.opportunity_service import OpportunityService
from campusconnect.services.recommendation_service import RecommendationService
from campusconnect.storage.json_storage import JSONStorage
from campusconnect.utils.decorators import clear_all_caches


def test_recommendation_scoring_and_ranking():
    clear_all_caches()
    today = date.today()
    opportunities = [
        {
            "id": 1,
            "title": "Python & Robotics Hackathon",
            "description": "Build autonomous systems with Python.",
            "category": "Hackathon",
            "tags": ["Python", "Robotics"],
            "deadline": (today + timedelta(days=5)).isoformat(),
        },
        {
            "id": 2,
            "title": "Campus Art Exhibition",
            "description": "Annual student painting showcase.",
            "category": "University Event",
            "tags": ["Art", "Design"],
            "deadline": (today + timedelta(days=3)).isoformat(),
        },
        {
            "id": 3,
            "title": "Data Science Seminar",
            "description": "Introductory seminar mentioning Python tools.",
            "category": "Seminar",
            "tags": ["Data"],
            "deadline": (today + timedelta(days=4)).isoformat(),
        },
        {
            "id": 4,
            "title": "Expired Python Workshop",
            "description": "Old Python event.",
            "category": "Workshop",
            "tags": ["Python"],
            "deadline": (today - timedelta(days=2)).isoformat(),
        },
    ]

    service = RecommendationService()
    results = service.recommend_opportunities(
        opportunities,
        interests=["Python", "Robotics"],
        reference_date=today,
    )

    assert [r["opportunity"]["id"] for r in results] == [1, 3]
    assert results[0]["score"] > results[1]["score"]
    assert "Python" in results[0]["matched_interests"]
    assert "Robotics" in results[0]["matched_interests"]


def test_recommendation_empty_interests():
    clear_all_caches()
    service = RecommendationService()
    results = service.recommend_opportunities(
        [{"id": 1, "title": "Python Hack", "deadline": "2099-01-01"}],
        interests=[],
    )
    assert results == []


def test_opportunity_service_duplicate_update_and_persistence(tmp_path):
    clear_all_caches()
    storage_path = tmp_path / "opportunities.json"
    service = OpportunityService(JSONStorage(storage_path))

    payload = {
        "title": "AI Robotics Challenge",
        "description": "Build smart robots",
        "category": "Competition",
        "organizer": "Robotics Club",
        "location": "Main Lab",
        "is_online": False,
        "start_date": "2027-02-01",
        "deadline": "2027-02-10",
        "registration_url": "https://example.com/robotics",
        "tags": ["Robotics", "AI"],
    }

    created = service.add_opportunity(payload)
    assert created["id"] == 1

    # Duplicate opportunity should be rejected
    try:
        service.add_opportunity(payload)
        assert False, "Expected ValueError for duplicate opportunity"
    except ValueError as exc:
        assert "Duplicate opportunity" in str(exc)

    # Update opportunity
    updated = service.update_opportunity(1, {"location": "Engineering Auditorium"})
    assert updated is not None
    assert updated["location"] == "Engineering Auditorium"

    # Re-create service on same JSON file to verify persistence
    reloaded_service = OpportunityService(JSONStorage(storage_path))
    reloaded = reloaded_service.get_opportunity_by_id(1)
    assert reloaded is not None
    assert reloaded["location"] == "Engineering Auditorium"
