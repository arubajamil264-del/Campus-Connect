
import pytest

from campusconnect.services.opportunity_service import OpportunityService


# Fake storage for testing
class FakeStorage:
    def __init__(self):
        self.data = []

    def load_data(self):
        return self.data

    def add_record(self, record):
        self.data.append(record)

    def save_data(self, data):
        self.data = data


# Fixture to create the service
@pytest.fixture
def service():
    storage = FakeStorage()
    return OpportunityService(storage)


# Helper function for valid data
def get_valid_data():
    return {
        "title": "AI Workshop",
        "category": "Workshop",
        "location": "Peshawar",
        "start_date": "2026-12-15",
        "deadline": "2026-12-20",
        "registration_url": "https://example.com/register"
    }


# 1. Test valid opportunity data
def test_valid_opportunity_data(service):
    data = get_valid_data()

    result = service.validate_data(data)

    assert result["title"] == "AI Workshop"
    assert result["category"] == "Workshop"
    assert isinstance(result, dict)


# 2. Test invalid opportunity data
def test_invalid_opportunity_data(service):
    data = get_valid_data()
    data["title"] = ""
    data["registration_url"] = "not-a-valid-url"

    with pytest.raises(ValueError):
        service.validate_data(data)


# 3. Test adding an opportunity
def test_add_opportunity(service):
    result = service.add_opportunity(get_valid_data())

    assert result["id"] == 1
    assert result["title"] == "AI Workshop"


# 4. Test retrieving all opportunities
def test_get_all_opportunities(service):
    service.add_opportunity(get_valid_data())

    result = service.get_all_opportunities()

    assert len(result) == 1
    assert result[0]["title"] == "AI Workshop"


# 5. Test finding an opportunity by ID
def test_get_opportunity_by_id(service):
    service.add_opportunity(get_valid_data())

    result = service.get_opportunity_by_id(1)

    assert result is not None
    assert result["id"] == 1
    assert result["title"] == "AI Workshop"


# 6. Test finding a non-existing opportunity
def test_get_non_existing_opportunity(service):
    result = service.get_opportunity_by_id(99)

    assert result is None


# 7. Test deleting an opportunity
def test_delete_opportunity(service):
    service.add_opportunity(get_valid_data())

    result = service.delete_opportunity(1)

    assert result is True
    assert service.get_all_opportunities() == []


# 8. Test deleting a non-existing opportunity
def test_delete_non_existing_opportunity(service):
    result = service.delete_opportunity(99)

    assert result is False
