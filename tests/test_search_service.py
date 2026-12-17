
import pytest
from datetime import date, timedelta

from campusconnect.services.search_service import SearchService


@pytest.fixture
def search_service():
    return SearchService()


@pytest.fixture
def sample_opportunities():
    today = date.today()

    return [
        {
            "id": "1",
            "title": "AI Workshop",
            "description": "Learn machine learning",
            "category": "Workshop",
            "location": "Peshawar, Pakistan",
            "deadline": (today + timedelta(days=2)).isoformat()
        },
        {
            "id": "2",
            "title": "Python Bootcamp",
            "description": "Learn Python programming",
            "category": "Workshop",
            "location": "Islamabad, Pakistan",
            "deadline": (today + timedelta(days=20)).isoformat()
        },
        {
            "id": "3",
            "title": "AI Robotics Hackathon",
            "description": "Build AI-powered robots",
            "category": "Hackathon",
            "location": "Peshawar, Pakistan",
            "deadline": (today - timedelta(days=2)).isoformat()
        },
        {
            "id": "4",
            "title": "Web Development Internship",
            "description": "Learn frontend development",
            "category": "Internship",
            "location": "Lahore, Pakistan",
            "deadline": today.isoformat()
        }
    ]


# Test 1: Keyword search returns multiple matching opportunities
def test_keyword_search_multiple_results(search_service, sample_opportunities):
    results = search_service.search_by_keyword(
        sample_opportunities, "AI"
    )

    assert len(results) == 2


# Test 2: Keyword search is case-insensitive
def test_keyword_search_case_insensitive(search_service, sample_opportunities):
    results = search_service.search_by_keyword(
        sample_opportunities, "ai"
    )

    assert len(results) == 2


# Test 3: Category filtering returns correct records
def test_filter_by_category(search_service, sample_opportunities):
    results = search_service.filter_by_category(
        sample_opportunities, "Workshop"
    )

    assert len(results) == 2
    assert all(opportunity["category"] == "Workshop" for opportunity in results)


# Test 4: Location filtering supports partial matching
def test_filter_by_location(search_service, sample_opportunities):
    results = search_service.filter_by_location(
        sample_opportunities, "Peshawar"
    )

    assert len(results) == 2


# Test 5: Upcoming deadlines exclude expired opportunities
def test_upcoming_deadlines_exclude_expired(search_service, sample_opportunities):
    results = search_service.get_upcoming_deadlines(
        sample_opportunities, days=7
    )

    result_ids = [opportunity["id"] for opportunity in results]

    assert "1" in result_ids
    assert "3" not in result_ids
    assert "2" not in result_ids


# Test 6: Today's deadline is considered upcoming
def test_todays_deadline_is_upcoming(search_service, sample_opportunities):
    results = search_service.get_upcoming_deadlines(
        sample_opportunities
    )

    result_ids = [opportunity["id"] for opportunity in results]

    assert "4" in result_ids


# Test 7: Expired deadlines exclude today's deadline
def test_expired_deadlines_exclude_today(search_service, sample_opportunities):
    results = search_service.get_expired_opportunities(
        sample_opportunities
    )

    result_ids = [opportunity["id"] for opportunity in results]

    assert "3" in result_ids
    assert "4" not in result_ids


# Test 8: Empty search results return an empty list
def test_empty_search_results(search_service, sample_opportunities):
    results = search_service.search_by_keyword(
        sample_opportunities, "QuantumPhysics"
    )

    assert results == []


# Extra Test: Deadline methods should not modify original data
def test_deadline_methods_do_not_modify_original_data(
    search_service, sample_opportunities
):
    original_deadlines = [
        opportunity["deadline"]
        for opportunity in sample_opportunities
    ]

    search_service.get_upcoming_deadlines(sample_opportunities)
    search_service.get_expired_opportunities(sample_opportunities)

    updated_deadlines = [
        opportunity["deadline"]
        for opportunity in sample_opportunities
    ]

    assert original_deadlines == updated_deadlines
