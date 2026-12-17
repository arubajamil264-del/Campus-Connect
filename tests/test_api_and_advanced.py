"""Tests for async API providers, decorators, generators, iterators, and CLI persistence."""

import asyncio
import json

import httpx

from campusconnect.api.api_client import ExternalOpportunityClient
from campusconnect.api.providers import DemoCampusProvider, TicketmasterProvider
from campusconnect.cli.menu import CampusConnectCLI
from campusconnect.services.opportunity_service import OpportunityService
from campusconnect.storage.json_storage import JSONStorage
from campusconnect.utils.decorators import cache_result, clear_all_caches, execution_time
from campusconnect.utils.generators import (
    filter_opportunities_generator,
    upcoming_deadlines_generator,
)
from campusconnect.utils.iterators import OpportunityCollection


def test_ticketmaster_missing_api_key_graceful():
    provider = TicketmasterProvider(api_key="")
    results = asyncio.run(provider.fetch_opportunities())
    assert results == []
    assert "Skipped" in provider.last_status


def test_ticketmaster_mock_success_and_error_handling():
    sample_payload = {
        "_embedded": {
            "events": [
                {
                    "id": "tm-1",
                    "name": "Tech Career Conference",
                    "url": "https://example.com/tm-event",
                    "info": "Annual technology conference for students.",
                    "dates": {"start": {"localDate": "2027-02-15"}},
                    "classifications": [{"segment": {"name": "Miscellaneous"}, "genre": {"name": "Tech"}}],
                    "_embedded": {
                        "venues": [
                            {
                                "name": "City Convention Hall",
                                "city": {"name": "Lahore"},
                                "country": {"name": "Pakistan"},
                            }
                        ]
                    },
                }
            ]
        }
    }

    def ok_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=sample_payload)

    provider = TicketmasterProvider(
        api_key="demo-key",
        transport=httpx.MockTransport(ok_handler),
    )
    events = asyncio.run(provider.fetch_opportunities())
    assert len(events) == 1
    assert events[0]["title"] == "Tech Career Conference"
    assert events[0]["source"] == "Ticketmaster"
    assert events[0]["record_type"] == "real"

    def error_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, text="Service Unavailable")

    failing_provider = TicketmasterProvider(
        api_key="demo-key",
        transport=httpx.MockTransport(error_handler),
    )
    assert asyncio.run(failing_provider.fetch_opportunities()) == []
    assert "HTTP 503" in failing_provider.last_status


def test_external_client_concurrent_gather_and_deduplication(tmp_path):
    clear_all_caches()
    storage = JSONStorage(tmp_path / "opportunities.json")
    service = OpportunityService(storage)
    client = ExternalOpportunityClient(
        service,
        providers=[TicketmasterProvider(api_key=""), DemoCampusProvider()],
    )

    first_run = asyncio.run(client.refresh_opportunities())
    assert first_run["added"] == 2
    assert first_run["skipped_duplicates"] == 0

    second_run = asyncio.run(client.refresh_opportunities())
    assert second_run["added"] == 0
    assert second_run["skipped_duplicates"] == 2


def test_decorators_generators_and_iterator():
    clear_all_caches()
    call_count = {"value": 0}

    @execution_time
    @cache_result
    def expensive_add(x: int, y: int) -> int:
        call_count["value"] += 1
        return x + y

    assert expensive_add(2, 3) == 5
    assert expensive_add(2, 3) == 5
    assert call_count["value"] == 1
    assert expensive_add.last_execution_time >= 0.0

    clear_all_caches()
    assert expensive_add(2, 3) == 5
    assert call_count["value"] == 2

    items = [
        {"id": 1, "title": "Python Lab", "category": "Workshop", "location": "Online", "is_online": True, "deadline": "2099-01-01"},
        {"id": 2, "title": "History Talk", "category": "Seminar", "location": "Hall", "is_online": False, "deadline": "2020-01-01"},
    ]
    filtered = list(filter_opportunities_generator(items, keyword="python", is_online=True))
    assert [x["id"] for x in filtered] == [1]

    upcoming = list(upcoming_deadlines_generator(items, days=None))
    assert [x["id"] for x in upcoming] == [1]

    collection = OpportunityCollection(items)
    assert len(collection) == 2
    assert [item["id"] for item in collection] == [1, 2]


def test_cli_end_to_end_workflow_and_persistence(tmp_path, monkeypatch, capsys):
    # Seed one opportunity in isolated temp directory
    opps_file = tmp_path / "opportunities.json"
    opps_file.write_text(
        json.dumps(
            [
                {
                    "id": 1,
                    "title": "Campus Python Hackathon",
                    "description": "Build CLI tools in Python",
                    "category": "Hackathon",
                    "organizer": "CS Club",
                    "location": "Main Lab",
                    "is_online": False,
                    "start_date": "2027-01-10",
                    "deadline": "2027-01-15",
                    "registration_url": "https://example.com/hack",
                    "eligibility": "All students",
                    "tags": ["Python"],
                    "source": "Demo",
                    "record_type": "demo",
                    "team_size": "2-4 members",
                    "theme": "Developer Tools",
                }
            ]
        ),
        encoding="utf-8",
    )

    # Simulate: Search -> by title "Python" -> View ID 1 -> Quick action Save (1)
    # Then Application Tracker (5) -> Update status (1) -> ID 1 -> Applied (2) -> notes -> Back (3) -> Exit (10)
    inputs = iter(
        [
            "2",         # Search Opportunities
            "1",         # Search by Title
            "Python",    # Query
            "1",         # View details for ID 1
            "1",         # Quick action: Save Bookmark
            "8",         # Back from Search menu
            "5",         # Application Tracker
            "1",         # Add/Update status
            "1",         # Opportunity ID 1
            "2",         # Status: Applied
            "Submitted form",  # Notes
            "3",         # Back from Application Tracker
            "10",        # Exit
        ]
    )
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(inputs))

    cli = CampusConnectCLI(data_dir=tmp_path)
    cli.run()
    output = capsys.readouterr().out
    assert "Campus Python Hackathon" in output
    assert "Opportunity saved to your bookmarks." in output
    assert "Updated application for Opportunity [1] to 'Applied'." in output

    # Restart CLI on same data_dir and confirm saved bookmark + application status persisted
    restarted_cli = CampusConnectCLI(data_dir=tmp_path)
    assert restarted_cli.application_service.get_saved_opportunity_ids() == [1]
    app_record = restarted_cli.application_service.get_application_for_opportunity(1)
    assert app_record is not None
    assert app_record["status"] == "Applied"
    assert app_record["notes"] == "Submitted form"
