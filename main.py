#!/usr/bin/env python3
"""
python-termuxxx: Modular Termux automation & utility suite.
Zero third-party dependencies — built strictly on Python's standard library.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import secrets
import shutil
import socket
import string
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# --- Configuration ---
STORAGE_DIR = Path.home() / "storage"
DOWNLOADS_DIR = STORAGE_DIR / "downloads"
NOTES_FILE = Path.home() / "termux_notes.log"
DEFAULT_CHECK_URL = "https://ragstoriches.com"

FILE_CATEGORIES: Dict[str, set[str]] = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".csv", ".xlsx"},
    "Archives": {".zip", ".tar", ".gz", ".7z", ".rar"},
    "Media": {".mp3", ".mp4", ".mkv", ".wav", ".flac", ".m4a"},
    "Code": {".py", ".js", ".html", ".css", ".json", ".sh", ".yaml", ".yml"},
}


# --- Helpers ---
def _unique_destination(dest_dir: Path, filename: str) -> Path:
    """Return a non-colliding path by appending _1, _2, etc. if needed."""
    candidate = dest_dir / filename
    if not candidate.exists():
        return candidate

    stem, suffix = candidate.stem, candidate.suffix
    counter = 1
    while True:
        new_candidate = dest_dir / f"{stem}_{counter}{suffix}"
        if not new_candidate.exists():
            return new_candidate
        counter += 1


def _get_battery_status() -> Optional[dict]:
    """Query Termux:API for battery status if installed."""
    if shutil.which("termux-battery-status") is None:
        return None
    try:
        result = subprocess.run(
            ["termux-battery-status"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )
        return json.loads(result.stdout)
    except (subprocess.SubprocessError, json.JSONDecodeError, OSError):
        return None


def _get_local_ip() -> str:
    """Determine the primary local IP address without sending external traffic."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        return "Unavailable"


# --- 1. System Check & Diagnostics ---
def show_system_check() -> None:
    """Display Termux runtime, storage, network, and battery diagnostics."""
    prefix = os.environ.get("PREFIX", "Not set")
    total, used, free = shutil.disk_usage(Path.home())
    gb = 1024**3

    print("\n--- System & Environment Check ---")
    print(f"Python Version : {sys.version.split()[0]}")
    print(f"Platform       : {platform.system()} ({platform.machine()})")
    print(f"PREFIX         : {prefix}")
    print(f"Home Directory : {Path.home()}")
    print(f"Storage Linked : {'Yes' if STORAGE_DIR.exists() else 'No (run termux-setup-storage)'}")
    print(f"Disk Space     : {free / gb:.2f} GB free / {total / gb:.2f} GB total ({used / total * 100:.1f}% used)")
    print(f"Local IP       : {_get_local_ip()}")

    battery = _get_battery_status()
    if battery:
        print(f"Battery        : {battery.get('percentage')}% ({battery.get('status')}, {battery.get('temperature')}°C)")
    else:
        print("Battery        : N/A (install Termux:API for battery stats)")


# --- 2. Safe File Organizer ---
def organize_downloads(apply: bool = False) -> None:
    """Sort top-level files in ~/storage/downloads into category subfolders."""
    if not DOWNLOADS_DIR.exists():
        print(f"\n[!] Downloads folder not found: {DOWNLOADS_DIR}")
        print("    Run 'termux-setup-storage' first to link Android storage.")
        return

    mode_label = "LIVE MOVE" if apply else "DRY RUN (no files moved)"
    print(f"\n--- Downloads Organizer [{mode_label}] ---")

    moved = 0
    for item in sorted(DOWNLOADS_DIR.iterdir()):
        if not item.is_file() or item.name.startswith("."):
            continue

        ext = item.suffix.lower()
        target_folder = next(
            (cat for cat, exts in FILE_CATEGORIES.items() if ext in exts),
            "Others",
        )
        dest_dir = DOWNLOADS_DIR / target_folder
        dest_path = _unique_destination(dest_dir, item.name)

        if apply:
            dest_dir.mkdir(exist_ok=True)
            shutil.move(str(item), str(dest_path))
            print(f"  [MOVED] {item.name} -> {target_folder}/{dest_path.name}")
        else:
            print(f"  [PLAN]  {item.name} -> {target_folder}/{dest_path.name}")
        moved += 1

    if moved == 0:
        print("  Folder is already clean — no top-level files to sort.")
    elif not apply:
        print(f"\n  {moved} file(s) would be organized. Re-run with apply=True or '--organize --apply' to execute.")
    else:
        print(f"\n  Done! Organized {moved} file(s).")


# --- 3. Daily Utility Tools ---
def add_quick_note(text: Optional[str] = None) -> None:
    """Append a timestamped note to ~/termux_notes.log."""
    note = (text if text is not None else input("\nEnter note: ")).strip()
    if not note:
        print("[!] Empty note discarded.")
        return

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with NOTES_FILE.open("a", encoding="utf-8") as fh:
        fh.write(f"[{timestamp}] {note}\n")
    print(f"[+] Saved to {NOTES_FILE}")


def generate_password(length: int = 16) -> None:
    """Generate a cryptographically secure random password."""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
    pwd = "".join(secrets.choice(alphabet) for _ in range(max(length, 8)))
    print(f"\nGenerated Password ({max(length, 8)} chars):\n  {pwd}")


def compute_sha256(file_path: str) -> None:
    """Calculate the SHA-256 checksum of a file."""
    path = Path(file_path).expanduser()
    if not path.is_file():
        print(f"[!] File not found: {path}")
        return

    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(8192), b""):
            digest.update(chunk)
    print(f"\nSHA-256 ({path.name}):\n  {digest.hexdigest()}")


def utility_menu() -> None:
    """Submenu for daily utility tools."""
    print("\n--- Daily Utilities ---")
    print("1. Add timestamped quick note")
    print("2. Generate secure password")
    print("3. Calculate file SHA-256 checksum")
    print("4. Back to main menu")

    choice = input("Select (1-4): ").strip()
    if choice == "1":
        add_quick_note()
    elif choice == "2":
        raw_len = input("Length [default 16]: ").strip()
        length = int(raw_len) if raw_len.isdigit() else 16
        generate_password(length)
    elif choice == "3":
        target = input("Enter file path (e.g. main.py): ").strip()
        compute_sha256(target)


# --- 4. API & Uptime Checker ---
def check_website_uptime(url: str = DEFAULT_CHECK_URL) -> None:
    """Check HTTP status code and response latency for a target URL."""
    target = url.strip() or DEFAULT_CHECK_URL
    if not target.startswith(("http://", "https://")):
        target = f"https://{target}"

    print(f"\n--- API / Uptime Check: {target} ---")
    req = urllib.request.Request(
        target,
        headers={"User-Agent": "python-termuxxx/1.0"},
        method="HEAD",
    )

    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            elapsed_ms = (time.perf_counter() - start) * 1000
            print(f"Status  : {resp.status} {resp.reason}")
            print(f"Latency : {elapsed_ms:.1f} ms")
    except urllib.error.HTTPError as exc:
        elapsed_ms = (time.perf_counter() - start) * 1000
        print(f"Status  : HTTP {exc.code} {exc.reason}")
        print(f"Latency : {elapsed_ms:.1f} ms")
    except urllib.error.URLError as exc:
        print(f"Status  : Unreachable ({exc.reason})")


# --- Interactive Menu & CLI ---
def prompt_menu() -> None:
    """Run the interactive Termux CLI menu."""
    while True:
        print("\n=== python-termuxxx Pro Suite ===")
        print("1. System & environment check")
        print("2. Organize Downloads (dry run)")
        print("3. Organize Downloads (LIVE move)")
        print("4. Daily utilities (notes, password, hash)")
        print("5. Website / API uptime check")
        print("6. Exit")

        choice = input("Select an option (1-6): ").strip()

        if choice == "1":
            show_system_check()
        elif choice == "2":
            organize_downloads(apply=False)
        elif choice == "3":
            confirm = input("Move files in ~/storage/downloads? (y/N): ").strip().lower()
            if confirm == "y":
                organize_downloads(apply=True)
            else:
                print("Cancelled.")
        elif choice == "4":
            utility_menu()
        elif choice == "5":
            url = input(f"URL [{DEFAULT_CHECK_URL}]: ").strip()
            check_website_uptime(url or DEFAULT_CHECK_URL)
        elif choice == "6":
            print("Exiting. Goodbye!")
            break
        else:
            print("Invalid selection. Please enter 1-6.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Modular Python utility suite for Termux.")
    parser.add_argument("--check", action="store_true", help="Run system and environment diagnostics.")
    parser.add_argument("--organize", action="store_true", help="Preview Downloads folder organization.")
    parser.add_argument("--apply", action="store_true", help="Actually move files when used with --organize.")
    parser.add_argument("--uptime", metavar="URL", nargs="?", const=DEFAULT_CHECK_URL, help="Check website status and latency.")
    parser.add_argument("--note", metavar="TEXT", help="Append a timestamped quick note.")
    parser.add_argument("--password", type=int, nargs="?", const=16, metavar="LEN", help="Generate a secure password.")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    # Direct CLI mode if any flag is passed
    if any([args.check, args.organize, args.uptime is not None, args.note is not None, args.password is not None]):
        if args.check:
            show_system_check()
        if args.organize:
            organize_downloads(apply=args.apply)
        if args.uptime is not None:
            check_website_uptime(args.uptime)
        if args.note is not None:
            add_quick_note(args.note)
        if args.password is not None:
            generate_password(args.password)
        return 0

    prompt_menu()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
