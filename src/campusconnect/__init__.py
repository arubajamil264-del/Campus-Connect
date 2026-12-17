"""CampusConnect package entry point."""

from campusconnect.cli.menu import run_menu


def main() -> None:
    """Launch the CampusConnect CLI application."""
    run_menu()


__all__ = ["main", "run_menu"]
