#!/usr/bin/env python3
"""Starter Python script for Termux."""

import os
import platform
import sys
from pathlib import Path


def show_environment() -> None:
    """Display basic runtime and Termux environment details."""
    prefix = os.environ.get("PREFIX", "Not set")
    home = str(Path.home())
    storage_linked = Path.home().joinpath("storage").exists()

    print("\n--- Environment Info ---")
    print(f"Python version : {sys.version.split()[0]}")
    print(f"Platform       : {platform.system()} ({platform.machine()})")
    print(f"PREFIX         : {prefix}")
    print(f"Home directory : {home}")
    print(f"Storage linked : {'Yes (~/storage found)' if storage_linked else 'No (run termux-setup-storage if needed)'}")


def run_demo_task() -> None:
    """Placeholder for your main Termux automation or utility logic."""
    print("\nRunning demo task...")
    print("Tip: Edit run_demo_task() in main.py to add your custom script logic.")


def prompt_menu() -> None:
    """Interactive CLI menu for running tasks."""
    while True:
        print("\n=== python-termuxxx Menu ===")
        print("1. Show environment info")
        print("2. Run demo task")
        print("3. Exit")

        choice = input("Select an option (1-3): ").strip()

        if choice == "1":
            show_environment()
        elif choice == "2":
            run_demo_task()
        elif choice == "3":
            print("Exiting. Goodbye!")
            break
        else:
            print("Invalid selection. Please enter 1, 2, or 3.")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] in {"--env", "-e"}:
        show_environment()
        return

    prompt_menu()


if __name__ == "__main__":
    main()
