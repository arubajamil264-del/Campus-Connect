"""Interactive menu-driven CLI for CampusConnect."""

import asyncio
from pathlib import Path
from typing import Any, Optional

from campusconnect.api.api_client import ExternalOpportunityClient
from campusconnect.api.schemas import ALLOWED_CATEGORIES
from campusconnect.models.application import ALLOWED_APPLICATION_STATUSES
from campusconnect.models.opportunity import create_opportunity_from_dict
from campusconnect.services.application_service import ApplicationService
from campusconnect.services.recommendation_service import RecommendationService
from campusconnect.services.reminder_service import ReminderService
from campusconnect.services.opportunity_service import OpportunityService
from campusconnect.services.search_service import SearchService
from campusconnect.services.student_service import StudentService
from campusconnect.storage.json_storage import JSONStorage
from campusconnect.utils.iterators import OpportunityCollection
from campusconnect.utils.validators import (
    is_valid_http_url,
    parse_comma_separated_list,
    parse_iso_date,
)

# Resolve project root reliably without hardcoded absolute paths
DEFAULT_DATA_DIR = Path(__file__).resolve().parents[3] / "data"


class CampusConnectCLI:
    """Beginner-friendly menu-driven terminal interface for CampusConnect."""

    def __init__(self, data_dir: Optional[Path] = None) -> None:
        self.data_dir = Path(data_dir) if data_dir is not None else DEFAULT_DATA_DIR
        self.opportunities_storage = JSONStorage(self.data_dir / "opportunities.json")
        self.saved_storage = JSONStorage(self.data_dir / "saved_opportunities.json")
        self.applications_storage = JSONStorage(self.data_dir / "applications.json")
        self.profile_storage = JSONStorage(self.data_dir / "student_profile.json")

        # Safely initialize missing JSON files without resetting existing data
        self.opportunities_storage.initialize_file([])
        self.saved_storage.initialize_file([])
        self.applications_storage.initialize_file([])
        self.profile_storage.initialize_file(
            {
                "student_id": 1,
                "name": "Student",
                "email": "",
                "university": "",
                "field_of_study": "",
                "interests": ["Python", "Artificial Intelligence", "Robotics"],
                "saved_opportunities": [],
            }
        )

        self.opportunity_service = OpportunityService(self.opportunities_storage)
        self.search_service = SearchService()
        self.recommendation_service = RecommendationService()
        self.application_service = ApplicationService(
            self.saved_storage, self.applications_storage
        )
        self.reminder_service = ReminderService()
        self.student_service = StudentService(self.profile_storage)
        self.api_client = ExternalOpportunityClient(self.opportunity_service)

    # ------------------------------------------------------------------
    # Display helpers
    # ------------------------------------------------------------------

    @staticmethod
    def print_header(title: str) -> None:
        print("\n" + "=" * 54)
        print(f"  {title}")
        print("=" * 54)

    @staticmethod
    def display_main_menu() -> None:
        print(
            """
================================================
                 CAMPUSCONNECT
       CAMPUS EVENT & OPPORTUNITY HUB
================================================

1. Explore Opportunities
2. Search Opportunities
3. Recommended For You
4. Saved Opportunities
5. Application Tracker
6. Upcoming Deadlines
7. Add New Opportunity
8. Manage My Profile
9. Refresh External Opportunities
10. Exit
"""
        )

    @staticmethod
    def print_opportunity_list(opportunities: list[dict[str, Any]]) -> None:
        if not opportunities:
            print("\nNo opportunities found.")
            return

        print(f"\nFound {len(opportunities)} opportunity(ies):")
        print("-" * 82)
        collection = OpportunityCollection(opportunities)
        for opp in collection:
            mode = "Online" if opp.get("is_online") else "Physical"
            rec_type = opp.get("record_type", "demo")
            print(
                f"[{opp.get('id')}] {opp.get('title')} | "
                f"{opp.get('category')} | {mode} | "
                f"Deadline: {opp.get('deadline')} | ({rec_type})"
            )
        print("-" * 82)

    def prompt_int(self, prompt_text: str) -> Optional[int]:
        raw = input(prompt_text).strip()
        if not raw:
            return None
        try:
            return int(raw)
        except ValueError:
            print("Invalid number. Please enter a valid numeric ID.")
            return None

    def show_opportunity_detail_by_id(self, opportunity_id: int) -> None:
        model = self.opportunity_service.get_opportunity_model(opportunity_id)
        if model is None:
            print(f"\nOpportunity with ID {opportunity_id} was not found.")
            return

        print("\n" + "-" * 54)
        print(model.get_details())
        app = self.application_service.get_application_for_opportunity(opportunity_id)
        if app:
            print(f"  App Status  : {app['status']} (Updated: {app['updated_at']})")
        saved_ids = self.application_service.get_saved_opportunity_ids()
        print(f"  Bookmarked  : {'Yes' if opportunity_id in saved_ids else 'No'}")
        print("-" * 54)

    def _offer_detail_or_action(self, opportunities: list[dict[str, Any]]) -> None:
        if not opportunities:
            return
        opp_id = self.prompt_int("\nEnter an Opportunity ID to view full details (or Enter to go back): ")
        if opp_id is None:
            return
        self.show_opportunity_detail_by_id(opp_id)
        self._quick_opportunity_actions(opp_id)

    def _quick_opportunity_actions(self, opportunity_id: int) -> None:
        if self.opportunity_service.get_opportunity_by_id(opportunity_id) is None:
            return
        print("\nQuick Actions: [1] Save Bookmark  [2] Update Application Status  [Enter] Back")
        action = input("Choose an action: ").strip()
        if action == "1":
            if self.application_service.save_opportunity(opportunity_id):
                print("Opportunity saved to your bookmarks.")
            else:
                print("This opportunity is already in your saved list.")
        elif action == "2":
            self._prompt_update_application_status(opportunity_id)

    # ------------------------------------------------------------------
    # Feature 1: Explore Opportunities
    # ------------------------------------------------------------------

    def handle_explore_opportunities(self) -> None:
        while True:
            self.print_header("EXPLORE OPPORTUNITIES")
            opportunities = self.opportunity_service.get_all_opportunities()
            self.print_opportunity_list(opportunities)
            print(
                "\n1. View Full Details by ID\n"
                "2. Filter by Category\n"
                "3. Update an Opportunity\n"
                "4. Delete an Opportunity\n"
                "5. Back to Main Menu"
            )
            choice = input("\nEnter your choice: ").strip()
            if choice == "1":
                opp_id = self.prompt_int("Enter Opportunity ID: ")
                if opp_id is not None:
                    self.show_opportunity_detail_by_id(opp_id)
                    self._quick_opportunity_actions(opp_id)
            elif choice == "2":
                category = self._choose_category()
                if category:
                    filtered = self.search_service.filter_by_category(opportunities, category)
                    self.print_opportunity_list(filtered)
                    self._offer_detail_or_action(filtered)
            elif choice == "3":
                self._handle_update_opportunity()
            elif choice == "4":
                self._handle_delete_opportunity()
            elif choice == "5":
                break
            else:
                print("Invalid choice. Please enter 1-5.")

    def _choose_category(self) -> Optional[str]:
        print("\nSelect a category:")
        for index, category in enumerate(ALLOWED_CATEGORIES, start=1):
            print(f"  {index}. {category}")
        raw = input("Enter category number (or Enter to cancel): ").strip()
        if not raw:
            return None
        try:
            idx = int(raw)
            if 1 <= idx <= len(ALLOWED_CATEGORIES):
                return ALLOWED_CATEGORIES[idx - 1]
        except ValueError:
            pass
        print("Invalid category selection.")
        return None

    def _handle_update_opportunity(self) -> None:
        opp_id = self.prompt_int("Enter Opportunity ID to update: ")
        if opp_id is None:
            return
        existing = self.opportunity_service.get_opportunity_by_id(opp_id)
        if existing is None:
            print(f"Opportunity ID {opp_id} not found.")
            return

        print("Press Enter to keep the current value in brackets.")
        updates: dict[str, Any] = {}

        new_title = input(f"Title [{existing['title']}]: ").strip()
        if new_title:
            updates["title"] = new_title

        new_desc = input(f"Description [{existing.get('description', '')[:40]}...]: ").strip()
        if new_desc:
            updates["description"] = new_desc

        new_loc = input(f"Location [{existing['location']}]: ").strip()
        if new_loc:
            updates["location"] = new_loc

        new_mode = input(
            f"Is Online? (y/n) [{'y' if existing.get('is_online') else 'n'}]: "
        ).strip().lower()
        if new_mode in {"y", "yes"}:
            updates["is_online"] = True
        elif new_mode in {"n", "no"}:
            updates["is_online"] = False

        new_start = input(f"Start Date YYYY-MM-DD [{existing['start_date']}]: ").strip()
        if new_start:
            updates["start_date"] = new_start

        new_deadline = input(f"Deadline YYYY-MM-DD [{existing['deadline']}]: ").strip()
        if new_deadline:
            updates["deadline"] = new_deadline

        new_url = input(f"Registration URL [{existing['registration_url']}]: ").strip()
        if new_url:
            updates["registration_url"] = new_url

        new_tags = input(
            f"Tags comma-separated [{', '.join(existing.get('tags', []))}]: "
        ).strip()
        if new_tags:
            updates["tags"] = parse_comma_separated_list(new_tags)

        if not updates:
            print("No changes entered.")
            return

        try:
            updated = self.opportunity_service.update_opportunity(opp_id, updates)
            if updated:
                print(f"Opportunity [{opp_id}] updated successfully.")
        except ValueError as exc:
            print(f"Update failed: {exc}")

    def _handle_delete_opportunity(self) -> None:
        opp_id = self.prompt_int("Enter Opportunity ID to delete: ")
        if opp_id is None:
            return
        existing = self.opportunity_service.get_opportunity_by_id(opp_id)
        if existing is None:
            print(f"Opportunity ID {opp_id} not found.")
            return
        confirm = input(f"Delete '{existing['title']}'? (y/n): ").strip().lower()
        if confirm not in {"y", "yes"}:
            print("Deletion cancelled.")
            return
        if self.opportunity_service.delete_opportunity(opp_id):
            self.application_service.remove_saved_opportunity(opp_id)
            self.application_service.delete_application(opp_id)
            print(f"Opportunity [{opp_id}] deleted.")

    # ------------------------------------------------------------------
    # Feature 2: Search & Filtering
    # ------------------------------------------------------------------

    def handle_search_opportunities(self) -> None:
        while True:
            self.print_header("SEARCH & FILTER OPPORTUNITIES")
            print(
                "1. Search by Title\n"
                "2. Search by Keyword (Title, Description, Tags, Organizer)\n"
                "3. Filter by Category\n"
                "4. Filter by Location\n"
                "5. Filter by Online / Physical Mode\n"
                "6. View Upcoming Opportunities\n"
                "7. View Expired Opportunities\n"
                "8. Back to Main Menu"
            )
            choice = input("\nEnter your choice: ").strip()
            opportunities = self.opportunity_service.get_all_opportunities()
            results: list[dict[str, Any]] = []

            if choice == "1":
                query = input("Enter title text: ").strip()
                results = self.search_service.search_by_title(opportunities, query)
            elif choice == "2":
                keyword = input("Enter keyword: ").strip()
                results = self.search_service.search_by_keyword(opportunities, keyword)
            elif choice == "3":
                category = self._choose_category()
                if category is None:
                    continue
                results = self.search_service.filter_by_category(opportunities, category)
            elif choice == "4":
                location = input("Enter city or venue name: ").strip()
                results = self.search_service.filter_by_location(opportunities, location)
            elif choice == "5":
                mode = input("Enter 'online' or 'physical': ").strip().lower()
                if mode not in {"online", "physical"}:
                    print("Please enter 'online' or 'physical'.")
                    continue
                results = self.search_service.filter_by_mode(
                    opportunities, is_online=(mode == "online")
                )
            elif choice == "6":
                results = self.search_service.get_upcoming_opportunities(opportunities)
            elif choice == "7":
                results = self.search_service.get_expired_opportunities(opportunities)
            elif choice == "8":
                break
            else:
                print("Invalid choice. Please enter 1-8.")
                continue

            self.print_opportunity_list(results)
            self._offer_detail_or_action(results)

    # ------------------------------------------------------------------
    # Feature 6: Recommendations
    # ------------------------------------------------------------------

    def handle_recommendations(self) -> None:
        self.print_header("RECOMMENDED FOR YOU")
        profile = self.student_service.get_profile()
        interests = profile.interests

        print(f"Profile Interests: {', '.join(interests) if interests else 'None set'}")
        custom = input(
            "Press Enter to use your profile interests, or type custom interests (comma-separated): "
        ).strip()
        if custom:
            interests = parse_comma_separated_list(custom)

        if not interests:
            print("Please add at least one interest in 'Manage My Profile' first.")
            return

        opportunities = self.opportunity_service.get_all_opportunities()
        recommendations = self.recommendation_service.recommend_opportunities(
            opportunities, interests
        )

        if not recommendations:
            print("\nNo upcoming opportunities matched those interests.")
            return

        print(f"\nTop {len(recommendations)} recommendation(s) for {', '.join(interests)}:")
        print("-" * 82)
        for rec in recommendations:
            opp = rec["opportunity"]
            matched = ", ".join(rec["matched_interests"])
            print(
                f"[{opp['id']}] {opp['title']} ({opp['category']}) | "
                f"Score: {rec['score']} | Matched: {matched} | Deadline: {opp['deadline']}"
            )
        print("-" * 82)
        self._offer_detail_or_action([rec["opportunity"] for rec in recommendations])

    # ------------------------------------------------------------------
    # Feature 3: Saved Opportunities
    # ------------------------------------------------------------------

    def handle_saved_opportunities(self) -> None:
        while True:
            self.print_header("SAVED OPPORTUNITIES")
            all_opps = self.opportunity_service.get_all_opportunities()
            saved = self.application_service.get_saved_opportunities(all_opps)
            self.print_opportunity_list(saved)

            print(
                "\n1. Save an Opportunity by ID\n"
                "2. Remove a Saved Opportunity by ID\n"
                "3. View Details of a Saved Opportunity\n"
                "4. Back to Main Menu"
            )
            choice = input("\nEnter your choice: ").strip()
            if choice == "1":
                opp_id = self.prompt_int("Enter Opportunity ID to save: ")
                if opp_id is None:
                    continue
                if self.opportunity_service.get_opportunity_by_id(opp_id) is None:
                    print(f"Opportunity ID {opp_id} does not exist.")
                elif self.application_service.save_opportunity(opp_id):
                    print(f"Opportunity [{opp_id}] saved!")
                else:
                    print(f"Opportunity [{opp_id}] is already saved.")
            elif choice == "2":
                opp_id = self.prompt_int("Enter Opportunity ID to remove: ")
                if opp_id is None:
                    continue
                if self.application_service.remove_saved_opportunity(opp_id):
                    print(f"Removed opportunity [{opp_id}] from saved list.")
                else:
                    print(f"Opportunity [{opp_id}] was not in your saved list.")
            elif choice == "3":
                opp_id = self.prompt_int("Enter Opportunity ID: ")
                if opp_id is not None:
                    self.show_opportunity_detail_by_id(opp_id)
            elif choice == "4":
                break
            else:
                print("Invalid choice. Please enter 1-4.")

    # ------------------------------------------------------------------
    # Feature 4: Application Tracker
    # ------------------------------------------------------------------

    def _prompt_update_application_status(self, opportunity_id: int) -> None:
        print("\nChoose Application Status:")
        for idx, status in enumerate(ALLOWED_APPLICATION_STATUSES, start=1):
            print(f"  {idx}. {status}")

        raw = input("Enter status number (1-5): ").strip()
        try:
            index = int(raw)
            if not (1 <= index <= len(ALLOWED_APPLICATION_STATUSES)):
                raise ValueError
            selected_status = ALLOWED_APPLICATION_STATUSES[index - 1]
        except ValueError:
            print("Invalid status selection.")
            return

        notes = input("Optional notes (or Enter to skip): ").strip()
        record = self.application_service.update_application_status(
            opportunity_id=opportunity_id,
            status=selected_status,
            notes=notes,
        )
        print(
            f"Updated application for Opportunity [{opportunity_id}] "
            f"to '{record['status']}'."
        )

    def handle_application_tracker(self) -> None:
        while True:
            self.print_header("APPLICATION TRACKER")
            applications = self.application_service.get_all_applications()
            if not applications:
                print("\nYou have no tracked applications yet.")
            else:
                print(f"\nTracking {len(applications)} application(s):")
                print("-" * 82)
                for app in applications:
                    opp = self.opportunity_service.get_opportunity_by_id(app["opportunity_id"])
                    title = opp["title"] if opp else f"Unknown Opportunity #{app['opportunity_id']}"
                    deadline = opp["deadline"] if opp else "N/A"
                    notes_part = f" | Notes: {app['notes']}" if app.get("notes") else ""
                    print(
                        f"Opp [{app['opportunity_id']}] {title} | "
                        f"Status: {app['status']} | Deadline: {deadline}{notes_part}"
                    )
                print("-" * 82)

            print(
                "\n1. Add or Update Application Status\n"
                "2. Remove Application Record\n"
                "3. Back to Main Menu"
            )
            choice = input("\nEnter your choice: ").strip()
            if choice == "1":
                opp_id = self.prompt_int("Enter Opportunity ID: ")
                if opp_id is None:
                    continue
                if self.opportunity_service.get_opportunity_by_id(opp_id) is None:
                    print(f"Opportunity ID {opp_id} does not exist.")
                    continue
                self._prompt_update_application_status(opp_id)
            elif choice == "2":
                opp_id = self.prompt_int("Enter Opportunity ID to remove from tracker: ")
                if opp_id is not None:
                    if self.application_service.delete_application(opp_id):
                        print("Application record removed.")
                    else:
                        print("No tracked application found for that Opportunity ID.")
            elif choice == "3":
                break
            else:
                print("Invalid choice. Please enter 1-3.")

    # ------------------------------------------------------------------
    # Feature 5: Deadline Manager
    # ------------------------------------------------------------------

    def handle_deadlines(self) -> None:
        while True:
            self.print_header("DEADLINE MANAGER")
            opportunities = self.opportunity_service.get_all_opportunities()
            summary = self.reminder_service.get_deadline_summary(opportunities)

            print(
                f"Summary: {len(summary['expiring_today'])} expiring today | "
                f"{len(summary['within_7_days'])} within 7 days | "
                f"{len(summary['upcoming'])} total upcoming | "
                f"{len(summary['expired'])} expired"
            )
            if summary["invalid_dates_skipped"] > 0:
                print(f"(Skipped {summary['invalid_dates_skipped']} record(s) with invalid dates.)")

            print(
                "\n1. Expiring Today\n"
                "2. Approaching Within 7 Days\n"
                "3. All Upcoming Deadlines\n"
                "4. Expired Opportunities\n"
                "5. Back to Main Menu"
            )
            choice = input("\nEnter your choice: ").strip()
            if choice == "1":
                self.print_opportunity_list(summary["expiring_today"])
                self._offer_detail_or_action(summary["expiring_today"])
            elif choice == "2":
                self.print_opportunity_list(summary["within_7_days"])
                self._offer_detail_or_action(summary["within_7_days"])
            elif choice == "3":
                self.print_opportunity_list(summary["upcoming"])
                self._offer_detail_or_action(summary["upcoming"])
            elif choice == "4":
                self.print_opportunity_list(summary["expired"])
                self._offer_detail_or_action(summary["expired"])
            elif choice == "5":
                break
            else:
                print("Invalid choice. Please enter 1-5.")

    # ------------------------------------------------------------------
    # Feature 1 (Add): Add New Opportunity
    # ------------------------------------------------------------------

    def handle_add_opportunity(self) -> None:
        self.print_header("ADD NEW OPPORTUNITY")
        title = input("Title: ").strip()
        if not title:
            print("Title cannot be empty. Cancelled.")
            return

        category = self._choose_category()
        if category is None:
            print("Category selection cancelled.")
            return

        description = input("Description: ").strip()
        organizer = input("Organizer [TBD]: ").strip() or "TBD"
        location = input("Location (city/campus or Online): ").strip()
        if not location:
            print("Location cannot be empty. Cancelled.")
            return

        mode_input = input("Is this online? (y/n) [n]: ").strip().lower()
        is_online = mode_input in {"y", "yes"}

        start_date_str = input("Start Date (YYYY-MM-DD): ").strip()
        if parse_iso_date(start_date_str) is None:
            print("Invalid start date format. Use YYYY-MM-DD.")
            return

        deadline_str = input("Registration Deadline (YYYY-MM-DD): ").strip()
        if parse_iso_date(deadline_str) is None:
            print("Invalid deadline format. Use YYYY-MM-DD.")
            return

        url = input("Registration URL (https://...): ").strip()
        if not is_valid_http_url(url):
            print("Invalid URL. Must start with http:// or https://.")
            return

        eligibility = input("Eligibility [Open to all students]: ").strip() or "Open to all students"
        raw_tags = input("Tags (comma-separated, e.g. Python, AI): ").strip()
        tags = parse_comma_separated_list(raw_tags)

        payload: dict[str, Any] = {
            "title": title,
            "description": description,
            "category": category,
            "organizer": organizer,
            "location": location,
            "is_online": is_online,
            "start_date": start_date_str,
            "deadline": deadline_str,
            "registration_url": url,
            "eligibility": eligibility,
            "tags": tags,
            "source": "Manual",
            "record_type": "real",
        }

        if category == "Hackathon":
            payload["team_size"] = input("Team Size [1-4 members]: ").strip() or "1-4 members"
            payload["theme"] = input("Theme [Open Innovation]: ").strip() or "Open Innovation"
        elif category == "Workshop":
            payload["duration"] = input("Duration [2 hours]: ").strip() or "2 hours"
            payload["skill_level"] = input("Skill Level [Beginner]: ").strip() or "Beginner"
        elif category == "Internship":
            payload["duration"] = input("Duration [8-12 weeks]: ").strip() or "8-12 weeks"
            payload["required_skill"] = input("Required Skill [Python]: ").strip() or "Python"

        try:
            created = self.opportunity_service.add_opportunity(payload)
            model = create_opportunity_from_dict(created)
            print(f"\nSuccessfully added Opportunity [{created['id']}]!")
            print(model.get_details())
        except ValueError as exc:
            print(f"\nCould not add opportunity: {exc}")

    # ------------------------------------------------------------------
    # Feature 7: Student Profile
    # ------------------------------------------------------------------

    def handle_manage_profile(self) -> None:
        while True:
            self.print_header("STUDENT PROFILE")
            profile = self.student_service.get_profile()
            print(f"Name           : {profile.name}")
            print(f"University     : {profile.university or 'Not set'}")
            print(f"Field of Study : {profile.field_of_study or 'Not set'}")
            print(f"Email          : {profile.email or 'Not set'}")
            print(
                f"Interests      : {', '.join(profile.interests) if profile.interests else 'None'}"
            )

            print(
                "\n1. Update Profile Details\n"
                "2. Add Interests\n"
                "3. Replace Interests List\n"
                "4. Back to Main Menu"
            )
            choice = input("\nEnter your choice: ").strip()
            if choice == "1":
                print("Press Enter to keep current values.")
                name = input(f"Name [{profile.name}]: ").strip() or None
                university = input(f"University [{profile.university}]: ").strip() or None
                field = input(f"Field of Study [{profile.field_of_study}]: ").strip() or None
                email = input(f"Email [{profile.email}]: ").strip() or None
                try:
                    self.student_service.update_profile(
                        name=name,
                        university=university,
                        field_of_study=field,
                        email=email,
                    )
                    print("Profile updated and saved.")
                except ValueError as exc:
                    print(f"Invalid profile input: {exc}")
            elif choice == "2":
                raw = input("Enter interests to add (comma-separated): ").strip()
                new_items = parse_comma_separated_list(raw)
                added_count = 0
                for item in new_items:
                    if self.student_service.add_interest(item):
                        added_count += 1
                print(f"Added {added_count} new interest(s).")
            elif choice == "3":
                raw = input("Enter full list of interests (comma-separated): ").strip()
                interests = parse_comma_separated_list(raw)
                self.student_service.update_profile(interests=interests)
                print("Interests updated.")
            elif choice == "4":
                break
            else:
                print("Invalid choice. Please enter 1-4.")

    # ------------------------------------------------------------------
    # Feature 9: Async External Opportunities
    # ------------------------------------------------------------------

    def handle_refresh_external(self) -> None:
        self.print_header("REFRESH EXTERNAL OPPORTUNITIES")
        print("Fetching opportunities concurrently from configured providers...")
        try:
            summary = asyncio.run(self.api_client.refresh_opportunities())
        except Exception as exc:
            print(f"Unable to refresh external opportunities: {exc}")
            return

        print("\nProvider Statuses:")
        for status in summary["provider_statuses"]:
            print(f"  - {status}")
        print(
            f"\nSummary: fetched {summary['fetched']}, "
            f"added {summary['added']} new, "
            f"skipped {summary['skipped_duplicates']} duplicate(s)."
        )
        if summary["errors"]:
            print("Warnings:")
            for err in summary["errors"]:
                print(f"  ! {err}")

    # ------------------------------------------------------------------
    # Main Loop
    # ------------------------------------------------------------------

    def run(self) -> None:
        while True:
            self.display_main_menu()
            try:
                choice = input("Enter your choice: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n\nExiting CampusConnect. Goodbye!")
                break

            if choice == "1":
                self.handle_explore_opportunities()
            elif choice == "2":
                self.handle_search_opportunities()
            elif choice == "3":
                self.handle_recommendations()
            elif choice == "4":
                self.handle_saved_opportunities()
            elif choice == "5":
                self.handle_application_tracker()
            elif choice == "6":
                self.handle_deadlines()
            elif choice == "7":
                self.handle_add_opportunity()
            elif choice == "8":
                self.handle_manage_profile()
            elif choice == "9":
                self.handle_refresh_external()
            elif choice == "10":
                print("\nThank you for using CampusConnect!")
                break
            else:
                print("\nInvalid choice! Please enter a number from 1 to 10.")


def run_menu(data_dir: Optional[Path] = None) -> None:
    """Entry point function to launch the CampusConnect CLI."""
    cli = CampusConnectCLI(data_dir=data_dir)
    cli.run()
