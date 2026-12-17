
import pytest
from pydantic import ValidationError

from campusconnect.api.schemas import OpportunitySchema


# A helper function that provides valid opportunity data
def get_valid_data():
    return {
        "title": "AI Workshop",
        "category": "Workshop",
        "location": "Peshawar",
        "start_date": "2026-12-10",
        "deadline": "2026-12-20",
        "registration_url": "https://example.com/register"
    }


# Test A: Valid opportunity
def test_valid_opportunity():
    data = get_valid_data()

    opportunity = OpportunitySchema.model_validate(data)

    assert opportunity.title == "AI Workshop"


# Test B: Empty title
def test_empty_title():
    data = get_valid_data()
    data["title"] = "   "

    with pytest.raises(ValidationError):
        OpportunitySchema.model_validate(data)


# Test C: Invalid date
def test_invalid_date():
    data = get_valid_data()
    data["deadline"] = "tomorrow"

    with pytest.raises(ValidationError):
        OpportunitySchema.model_validate(data)


# Test D: Invalid URL
def test_invalid_url():
    data = get_valid_data()
    data["registration_url"] = "not-a-url"

    with pytest.raises(ValidationError):
        OpportunitySchema.model_validate(data)


# Test E: Invalid category
def test_invalid_category():
    data = get_valid_data()
    data["category"] = "Random"

    with pytest.raises(ValidationError):
        OpportunitySchema.model_validate(data)


# Test F: Start date after deadline
def test_start_date_after_deadline():
    data = get_valid_data()
    data["start_date"] = "2026-12-25"

    with pytest.raises(ValidationError):
        OpportunitySchema.model_validate(data)
