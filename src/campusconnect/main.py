"""Package module entry point for `python -m campusconnect.main`."""

from campusconnect.cli.menu import run_menu


def main() -> None:
    """Start the CampusConnect CLI application."""
    run_menu()


if __name__ == "__main__":
    main()
