"""Abstract and concrete asynchronous opportunity providers."""

import asyncio
import os
from abc import ABC, abstractmethod
from datetime import date, timedelta
from typing import Any, Optional

import httpx
from dotenv import load_dotenv
from pydantic import ValidationError

from campusconnect.api.schemas import TicketmasterEventSchema, TicketmasterResponseSchema
from campusconnect.utils.decorators import log_activity

load_dotenv()


class OpportunityProvider(ABC):
    """Abstract base class defining the contract for external opportunity providers."""

    name: str = "BaseProvider"

    def __init__(self) -> None:
        self.last_status: str = "Not run yet"

    @abstractmethod
    async def fetch_opportunities(self) -> list[dict[str, Any]]:
        """Asynchronously fetch and normalize opportunities into CampusConnect format."""


class TicketmasterProvider(OpportunityProvider):
    """Optional provider that fetches public events from the Ticketmaster Discovery API."""

    name = "Ticketmaster Discovery API"
    BASE_URL = "https://app.ticketmaster.com/discovery/v2/events.json"

    def __init__(
        self,
        api_key: Optional[str] = None,
        keyword: str = "conference",
        size: int = 5,
        timeout: float = 10.0,
        transport: Optional[httpx.AsyncBaseTransport] = None,
    ) -> None:
        super().__init__()
        self.api_key = api_key if api_key is not None else os.getenv("TICKETMASTER_API_KEY", "").strip()
        self.keyword = keyword
        self.size = size
        self.timeout = timeout
        self.transport = transport

    def _normalize_event(self, event: TicketmasterEventSchema) -> Optional[dict[str, Any]]:
        """Normalize a validated Ticketmaster event into CampusConnect's dictionary format."""
        raw_date = None
        if event.dates and event.dates.start:
            raw_date = event.dates.start.localDate

        if not raw_date:
            return None

        try:
            event_date = date.fromisoformat(raw_date)
        except ValueError:
            return None

        location = "See event URL"
        organizer = "Ticketmaster Listed Organizer"
        if event.embedded and event.embedded.venues:
            venue = event.embedded.venues[0]
            parts = [
                venue.name or "",
                (venue.city or {}).get("name", ""),
                (venue.country or {}).get("name", ""),
            ]
            cleaned_parts = [part for part in parts if part]
            if cleaned_parts:
                location = ", ".join(cleaned_parts)
            if venue.name:
                organizer = venue.name

        tags: list[str] = []
        for classification in event.classifications:
            segment = (classification.get("segment") or {}).get("name")
            genre = (classification.get("genre") or {}).get("name")
            for item in (segment, genre):
                if item and item.lower() != "undefined" and item not in tags:
                    tags.append(item)
        if not tags:
            tags = [self.keyword.title(), "Public Event"]

        description = event.info or event.pleaseNote or "Public event retrieved via Ticketmaster Discovery API."

        return {
            "title": event.name,
            "description": description[:400],
            "category": "Event",
            "organizer": organizer,
            "location": location,
            "is_online": False,
            "start_date": event_date.isoformat(),
            "deadline": event_date.isoformat(),
            "registration_url": str(event.url),
            "eligibility": "See official event page",
            "tags": tags,
            "source": "Ticketmaster",
            "record_type": "real",
        }

    @log_activity
    async def fetch_opportunities(self) -> list[dict[str, Any]]:
        """Fetch events asynchronously from Ticketmaster Discovery API."""
        if not self.api_key:
            self.last_status = "Skipped: TICKETMASTER_API_KEY is not configured."
            return []

        params = {
            "apikey": self.api_key,
            "keyword": self.keyword,
            "size": str(self.size),
        }

        try:
            client_kwargs: dict[str, Any] = {"timeout": self.timeout}
            if self.transport is not None:
                client_kwargs["transport"] = self.transport

            async with httpx.AsyncClient(**client_kwargs) as client:
                response = await client.get(self.BASE_URL, params=params)
                response.raise_for_status()
                payload = response.json()

            parsed = TicketmasterResponseSchema.model_validate(payload)
            events = parsed.embedded.events if parsed.embedded else []
            normalized: list[dict[str, Any]] = []
            for event in events:
                item = self._normalize_event(event)
                if item is not None:
                    normalized.append(item)

            self.last_status = f"Success: retrieved {len(normalized)} event(s) from Ticketmaster."
            return normalized

        except httpx.TimeoutException:
            self.last_status = "Error: Ticketmaster request timed out."
            return []
        except httpx.HTTPStatusError as exc:
            self.last_status = f"Error: Ticketmaster returned HTTP {exc.response.status_code}."
            return []
        except httpx.RequestError as exc:
            self.last_status = f"Error: Network request failed ({exc})."
            return []
        except (ValidationError, ValueError) as exc:
            self.last_status = f"Error: Invalid response format from Ticketmaster ({exc})."
            return []


class DemoCampusProvider(OpportunityProvider):
    """Offline-safe demo provider demonstrating concurrent async retrieval with asyncio.gather()."""

    name = "Demo Campus Feed"

    @log_activity
    async def fetch_opportunities(self) -> list[dict[str, Any]]:
        """Simulate asynchronous retrieval of clearly labeled demo campus announcements."""
        await asyncio.sleep(0.05)
        today = date.today()
        items = [
            {
                "title": "Campus Open-Source Sprint (Demo Feed)",
                "description": "Collaborative student coding sprint focused on Python CLI tools and documentation.",
                "category": "Workshop",
                "organizer": "Campus Developer Society (Demo)",
                "location": "Engineering Auditorium",
                "is_online": False,
                "start_date": (today + timedelta(days=12)).isoformat(),
                "deadline": (today + timedelta(days=15)).isoformat(),
                "registration_url": "https://example.com/demo-open-source-sprint",
                "eligibility": "All university students",
                "tags": ["Python", "Open Source", "Git"],
                "source": "Demo",
                "record_type": "demo",
                "duration": "4 hours",
                "skill_level": "Beginner",
            },
            {
                "title": "Applied AI Study Jam (Demo Feed)",
                "description": "Peer-led study session covering prompt engineering, Python APIs, and project demos.",
                "category": "Seminar",
                "organizer": "AI Student Chapter (Demo)",
                "location": "Online",
                "is_online": True,
                "start_date": (today + timedelta(days=6)).isoformat(),
                "deadline": (today + timedelta(days=9)).isoformat(),
                "registration_url": "https://example.com/demo-ai-study-jam",
                "eligibility": "Undergraduate and graduate students",
                "tags": ["Artificial Intelligence", "Python", "Machine Learning"],
                "source": "Demo",
                "record_type": "demo",
            },
        ]
        self.last_status = f"Success: retrieved {len(items)} demo feed item(s)."
        return items
