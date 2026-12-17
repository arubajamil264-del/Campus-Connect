# CampusConnect – Campus Event & Opportunity Aggregator

CampusConnect is a beginner-friendly, menu-driven Python CLI application designed to help university students discover, organize, bookmark, and track academic and extracurricular opportunities in one place.

---

## Problem Statement

University students often hear about hackathons, workshops, internships, scholarships, competitions, seminars, and campus events across scattered group chats, emails, and notice boards. Because information is fragmented, students miss registration deadlines or lose track of which opportunities they have applied to.

## Objectives

- Centralize student opportunities in a single, searchable terminal application.
- Help students filter opportunities by category, location, online/physical format, and deadline status.
- Provide keyword-based personalized recommendations aligned with student interests.
- Allow students to bookmark interesting opportunities and track application statuses.
- Persist all data locally in JSON files without requiring an external database or account login.
- Demonstrate core and advanced Python concepts cleanly in a modular architecture.

---

## Features

- **Opportunity Management**: View all opportunities, inspect category-specific details, add new opportunities, update existing records, and delete entries.
- **Search & Filtering**: Case-insensitive partial search by title or keyword, plus filters for category, location, online/physical mode, upcoming events, and expired events.
- **Saved Opportunities**: Bookmark interesting opportunities and remove bookmarks while preventing duplicates.
- **Application Tracker**: Track progress across `Interested`, `Applied`, `Registered`, `Selected`, and `Rejected` with optional notes.
- **Deadline Manager**: View opportunities expiring today, approaching within 7 days, all upcoming deadlines, and expired opportunities using `datetime`.
- **Personalized Recommendations**: Keyword-based scoring algorithm matching student interests against opportunity titles, tags, descriptions, and categories.
- **Student Profile**: Store and update student name, university, field of study, email, and interests in JSON.
- **Optional External API Integration**: Asynchronously fetch public events from the Ticketmaster Discovery API (when an API key is configured) alongside a demo campus feed using `asyncio.gather()` and `httpx.AsyncClient`.

---

## Technologies Used

- **Python 3.13+**
- **uv** for project and dependency management
- **Pydantic v2** for schema validation
- **HTTPX** & **asyncio** for optional asynchronous external API calls
- **python-dotenv** for reading optional environment variables
- **JSON + pathlib** for persistent local storage
- **pytest** for automated testing

---

## Project Structure

```text
CampusConnect/
├── pyproject.toml
├── uv.lock
├── main.py
├── README.md
├── .env.example
├── .gitignore
├── data/
│   ├── opportunities.json
│   ├── saved_opportunities.json
│   ├── applications.json
│   └── student_profile.json
├── src/
│   └── campusconnect/
│       ├── __init__.py
│       ├── main.py
│       ├── models/
│       │   ├── __init__.py
│       │   ├── opportunity.py
│       │   ├── student.py
│       │   └── application.py
│       ├── services/
│       │   ├── __init__.py
│       │   ├── opportunity_service.py
│       │   ├── search_service.py
│       │   ├── recommendation_service.py
│       │   ├── application_service.py
│       │   ├── reminder_service.py
│       │   └── student_service.py
│       ├── storage/
│       │   ├── __init__.py
│       │   └── json_storage.py
│       ├── api/
│       │   ├── __init__.py
│       │   ├── api_client.py
│       │   ├── providers.py
│       │   └── schemas.py
│       ├── utils/
│       │   ├── __init__.py
│       │   ├── decorators.py
│       │   ├── generators.py
│       │   ├── iterators.py
│       │   └── validators.py
│       └── cli/
│           ├── __init__.py
│           └── menu.py
└── tests/
    ├── test_models.py
    ├── test_schemas.py
    ├── test_storage.py
    ├── test_opportunity_service.py
    ├── test_search_service.py
    ├── test_recommendations.py
    ├── test_applications_and_deadlines.py
    └── test_api_and_advanced.py
```

---

## Installation & Setup

1. **Install dependencies with `uv`** (from the project root):

   ```powershell
   uv sync
   ```

2. **Activate the virtual environment**:

   On Windows (PowerShell):
   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   On macOS / Linux:
   ```bash
   source .venv/bin/activate
   ```

---

## Running the CLI Application

You can start CampusConnect from the project root using any of these commands:

```powershell
uv run python main.py
```

Or using the installed script entry point:

```powershell
uv run campusconnect
```

Or after activating `.venv`:

```powershell
python main.py
```

---

## Optional External API Configuration

CampusConnect works completely offline using local JSON files. If you want to test live event retrieval with the **Ticketmaster Discovery API**:

1. Copy `.env.example` to `.env`:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Add your API key to `.env`:
   ```env
   TICKETMASTER_API_KEY=your_actual_api_key
   ```
3. Run option **9. Refresh External Opportunities** in the CLI menu.

If `TICKETMASTER_API_KEY` is not set, Ticketmaster retrieval is skipped gracefully while the rest of the application continues working normally.

---

## Sample Data

`data/opportunities.json` includes 18 initial sample records covering Hackathons, Workshops, Internships, Scholarships, Competitions, Seminars, and University Events. All sample records are clearly marked with `"source": "Demo"` and `"record_type": "demo"`, with a mix of today's deadlines, upcoming deadlines, and expired deadlines for testing every feature immediately.

---

## Running Tests

Run the test suite with `pytest`:

```powershell
uv run pytest -v
```

Or run targeted test modules:

```powershell
uv run pytest tests/test_models.py tests/test_schemas.py -v
uv run pytest tests/test_storage.py -v
uv run pytest tests/test_search_service.py tests/test_opportunity_service.py -v
uv run pytest tests/test_recommendations.py tests/test_applications_and_deadlines.py -v
uv run pytest tests/test_api_and_advanced.py -v
```

---

## Future Improvements

- Add a Streamlit web dashboard on top of the existing service and storage layers.
- Add CSV/Markdown export for saved opportunities and application history.
- Add additional verified external API providers using `OpportunityProvider`.
