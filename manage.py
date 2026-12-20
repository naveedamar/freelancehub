"""Command-line entry point for FreelanceHub."""
import os
import sys
from pathlib import Path


def main():
    if not Path(__file__).with_name("config").joinpath("settings.py").is_file():
        sys.exit("FreelanceHub is incomplete. Missing config/settings.py. No command ran.")
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
