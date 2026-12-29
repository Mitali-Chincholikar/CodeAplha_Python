"""
TASK 3 - Task Automation with Python Scripts (Advanced)

A complete automation toolkit that does ALL THREE required ideas plus a
bonus organizer, available both interactively (menu) and from the command
line (subcommands).

Features:
1. Move image files (.jpg default; .jpeg/.png optional) into a new folder
   - recursive search, dry-run preview, duplicate-name handling,
     move log, custom extensions
2. Extract all email addresses from .txt file(s) or a whole folder
   - regex extraction, validation, duplicate removal, per-domain counts,
     plain-text + CSV report output
3. Scrape webpage titles (+ meta description) and save results
   - multiple URLs, retries with backoff, timeouts, JSON + text output,
     per-URL success/failure status
4. BONUS: Organize any folder by file extension

Everything logs its actions to automation_log.txt. Standard library only.

Key concepts: os, shutil, re, urllib, argparse, file handling.
Run:  python3 task_automation.py            (interactive menu)
      python3 task_automation.py --help     (command-line usage)
"""

import argparse
import csv
import json
import os
import random
import re
import shutil
import sys
import time
import urllib.request
import urllib.error

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(SCRIPT_DIR, "automation_log.txt")
EMAILS_TXT = os.path.join(SCRIPT_DIR, "emails_found.txt")
EMAILS_CSV = os.path.join(SCRIPT_DIR, "emails_report.csv")
SCRAPE_JSON = os.path.join(SCRIPT_DIR, "scraped_results.json")
SCRAPE_TXT = os.path.join(SCRIPT_DIR, "scraped_results.txt")

EMAIL_REGEX = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
)
TITLE_REGEX = re.compile(r"<title[^>]*>(.*?)</title>",
                         re.IGNORECASE | re.DOTALL)
DESC_REGEX = re.compile(
    r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']',
    re.IGNORECASE | re.DOTALL)


# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

def log_action(message):
    """Append a timestamped line to the automation log."""
    try:
        stamp = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{stamp}] {message}\n")
    except OSError:
        pass


def ask(prompt):
    """Read one line; returns None when input is closed."""
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        return None


# ---------------------------------------------------------------------------
# 1. Move image files
# ---------------------------------------------------------------------------

def move_images(src, dest_name="", exts=(".jpg",), recursive=False,
                dry_run=False):
    """Move every file matching exts from src into a subfolder."""
    print("\n--- MOVE IMAGE FILES ---")

    if not src or not os.path.isdir(src):
        print(f"Folder not found: {src}")
        return

    dest_name = dest_name or "images"
    dest = os.path.join(src, dest_name)

    if os.path.exists(dest):
        print(f"'{dest_name}' already exists - reusing it.")
    else:
        if not dry_run:
            os.makedirs(dest)
            print(f"Created folder: {dest}")

    exts = tuple(e.lower().lstrip(".") for e in exts)
    exts = tuple("." + e for e in exts)

    files = []
    if recursive:
        for root, _, names in os.walk(src):
            if os.path.abspath(root) == os.path.abspath(dest):
                continue
            for name in names:
                if name.lower().endswith(exts):
                    files.append(os.path.join(root, name))
    else:
        for name in os.listdir(src):
            path = os.path.join(src, name)
            if os.path.isfile(path) and name.lower().endswith(exts):
                files.append(path)

    if not files:
        print("No matching image files found.")
        return

    print(f"Found {len(files)} matching file(s).")
    if dry_run:
        print("DRY RUN - preview only, nothing will be moved:")
        for path in files:
            print(f"  would move: {path}")
        return

    moved = 0
    for path in files:
        target = os.path.join(dest, os.path.basename(path))
        # Handle name collisions by appending a number
        if os.path.exists(target):
            stem, ext = os.path.splitext(os.path.basename(path))
            n = 1
            while os.path.exists(os.path.join(dest, f"{stem}({n}){ext}")):
                n += 1
            target = os.path.join(dest, f"{stem}({n}){ext}")
        shutil.move(path, target)
        print(f"Moved: {path} -> {target}")
        log_action(f"moved image: {path} -> {target}")
        moved += 1

    print(f"\nDone. {moved} file(s) moved to: {dest}")
    log_action(f"moved {moved} image file(s) into {dest}")


# ---------------------------------------------------------------------------
# 2. Extract email addresses
# ---------------------------------------------------------------------------

def extract_emails(src):
    """Extract and validate emails from a .txt file or a folder of .txt files."""
    print("\n--- EXTRACT EMAIL ADDRESSES ---")

    files = []
    if os.path.isdir(src):
        for root, _, names in os.walk(src):
            for name in names:
                if name.lower().endswith(".txt"):
                    files.append(os.path.join(root, name))
        if not files:
            print(f"No .txt files found in: {src}")
            return
        print(f"Scanning {len(files)} .txt file(s) in: {src}")
    elif os.path.isfile(src):
        files = [src]
    else:
        print(f"File or folder not found: {src}")
        return

    email_counts = {}
    for path in files:
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except OSError as error:
            print(f"Skipping (cannot read): {path} - {error}")
            continue
        for email in EMAIL_REGEX.findall(content):
            email_counts[email.lower()] = email_counts.get(email.lower(), 0) + 1

    # Basic validation: reject obviously fake TLDs
    valid = {}
    for email, count in email_counts.items():
        domain = email.split("@", 1)[1]
        if len(domain.rsplit(".", 1)[-1]) >= 2:
            valid[email] = count

    if not valid:
        print("No email addresses were found.")
        return

    emails = sorted(valid)
    try:
        with open(EMAILS_TXT, "w", encoding="utf-8") as f:
            for email in emails:
                f.write(email + "\n")

        with open(EMAILS_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Email", "Domain", "Occurrences"])
            for email in emails:
                writer.writerow([email, email.split("@", 1)[1],
                                 valid[email]])
    except OSError as error:
        print(f"Could not write the output files: {error}")
        return

    print(f"\nFound {len(emails)} unique email address(es):")
    for email in emails:
        print(f"  {email}  ({valid[email]} occurrence(s))")
    print(f"\nSaved to: {os.path.basename(EMAILS_TXT)}")
    print(f"Report  : {os.path.basename(EMAILS_CSV)}")
    log_action(f"extracted {len(emails)} unique email(s) from {len(files)} file(s)")


# ---------------------------------------------------------------------------
# 3. Scrape webpage titles
# ---------------------------------------------------------------------------

def fetch_url(url, retries=2, timeout=15):
    """Fetch a URL with retries and a browser-like user agent.

    Returns the page HTML as a string, or None if every attempt failed.
    """
    headers = {
        "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/120.0 Safari/537.36")
    }
    for attempt in range(retries + 1):
        try:
            request = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read().decode("utf-8", errors="ignore")
        except Exception:
            if attempt < retries:
                time.sleep(0.5 * (attempt + 1))  # simple backoff
    return None


def scrape_titles(urls):
    """Scrape title + meta description for every URL and save results."""
    print("\n--- SCRAPE WEBPAGE TITLES ---")

    results = []
    for url in urls:
        url = url.strip()
        if not url:
            continue
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        print(f"Fetching: {url}")
        html = fetch_url(url)
        if html is None:
            print(f"  FAILED - could not fetch the page.")
            results.append({"url": url, "status": "failed",
                            "title": "", "description": ""})
            log_action(f"scrape FAILED: {url}")
            continue

        title_match = TITLE_REGEX.search(html)
        desc_match = DESC_REGEX.search(html)
        title = " ".join(title_match.group(1).split()).strip() if title_match else ""
        description = " ".join(desc_match.group(1).split()).strip() if desc_match else ""

        print(f"  Title: {title or '(no title found)'}")
        results.append({"url": url, "status": "ok",
                        "title": title, "description": description})
        log_action(f"scraped title from {url}: {title}")

    if not results:
        print("No URLs to scrape.")
        return

    try:
        with open(SCRAPE_JSON, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

        with open(SCRAPE_TXT, "w", encoding="utf-8") as f:
            for r in results:
                f.write(f"URL: {r['url']}\n")
                f.write(f"Title: {r['title']}\n")
                f.write(f"Description: {r['description']}\n")
                f.write(f"Status: {r['status']}\n\n")
    except OSError as error:
        print(f"Could not write the output files: {error}")
        return

    ok = sum(1 for r in results if r["status"] == "ok")
    print(f"\nScraped {ok}/{len(results)} page(s) successfully.")
    print(f"Saved to: {os.path.basename(SCRAPE_JSON)}")
    print(f"          {os.path.basename(SCRAPE_TXT)}")


# ---------------------------------------------------------------------------
# 4. Bonus: organize folder by file type
# ---------------------------------------------------------------------------

def organize_folder(src, dry_run=False):
    """Move every file into a subfolder named after its extension."""
    print("\n--- ORGANIZE FOLDER BY FILE TYPE ---")

    if not src or not os.path.isdir(src):
        print(f"Folder not found: {src}")
        return

    groups = {}
    for name in os.listdir(src):
        path = os.path.join(src, name)
        if not os.path.isfile(path):
            continue
        ext = os.path.splitext(name)[1].lower().lstrip(".") or "no_extension"
        groups.setdefault(ext, []).append(path)

    if not groups:
        print("No files to organize in that folder.")
        return

    total = sum(len(v) for v in groups.values())
    print(f"Found {total} file(s) in {len(groups)} category(ies):")
    for ext, paths in sorted(groups.items()):
        print(f"  .{ext}: {len(paths)} file(s)")

    if dry_run:
        print("\nDRY RUN - preview only, nothing will be moved.")
        return

    moved = 0
    for ext, paths in groups.items():
        folder = os.path.join(src, ext if ext != "no_extension" else "no_extension")
        os.makedirs(folder, exist_ok=True)
        for path in paths:
            target = os.path.join(folder, os.path.basename(path))
            if os.path.exists(target):
                stem, e = os.path.splitext(os.path.basename(path))
                n = 1
                while os.path.exists(os.path.join(folder, f"{stem}({n}){e}")):
                    n += 1
                target = os.path.join(folder, f"{stem}({n}){e}")
            shutil.move(path, target)
            log_action(f"organized: {path} -> {target}")
            moved += 1

    print(f"\nDone. {moved} file(s) organized into extension folders.")
    log_action(f"organized {moved} file(s) in {src}")


# ---------------------------------------------------------------------------
# Interactive menu
# ---------------------------------------------------------------------------

def show_menu():
    print("\n" + "=" * 48)
    print("      TASK AUTOMATION WITH PYTHON SCRIPTS")
    print("=" * 48)
    print("1. Move image files (.jpg) to a new folder")
    print("2. Extract email addresses from .txt file(s)")
    print("3. Scrape webpage titles and descriptions")
    print("4. Organize a folder by file type (bonus)")
    print("5. View the action log")
    print("0. Exit")
    print("=" * 48)


def menu_loop():
    print("CodeAlpha - Task Automation Scripts (Advanced)")
    while True:
        show_menu()
        choice = ask("Choose an option (0-5): ")
        if choice is None:
            break

        if choice == "1":
            src = ask("Folder that contains the image files: ")
            if not src or not os.path.isdir(src):
                print("Folder not found.")
                continue
            dest = ask("Name of the new folder (default: images): ") or "images"
            exts = ask("Extensions, comma-separated (default: jpg): ") or "jpg"
            exts = tuple(e.strip() for e in exts.split(",") if e.strip())
            rec = ask("Search subfolders too? (y/n): ").lower() == "y"
            dry = ask("Preview only, move nothing? (y/n): ").lower() == "y"
            move_images(src, dest, exts, rec, dry)

        elif choice == "2":
            src = ask("Enter a .txt file or a folder of .txt files: ")
            if src:
                extract_emails(src)

        elif choice == "3":
            raw = ask("Enter one or more URLs (space/comma separated): ")
            if not raw:
                raw = "https://www.codealpha.tech"
            urls = re.split(r"[\s,]+", raw)
            scrape_titles(urls)

        elif choice == "4":
            src = ask("Folder to organize: ")
            if src:
                dry = ask("Preview only, move nothing? (y/n): ").lower() == "y"
                organize_folder(src, dry)

        elif choice == "5":
            if os.path.exists(LOG_FILE):
                with open(LOG_FILE, "r", encoding="utf-8") as f:
                    print("\n" + f.read().rstrip())
            else:
                print("\nNo actions logged yet.")

        elif choice == "0":
            print("Bye!")
            break
        else:
            print("Invalid choice. Please enter a number from 0 to 5.")


# ---------------------------------------------------------------------------
# Command-line interface
# ---------------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(
        description="CodeAlpha Task Automation Scripts (advanced)")
    sub = parser.add_subparsers(dest="command")

    p_move = sub.add_parser("move", help="Move image files to a new folder")
    p_move.add_argument("--src", required=True, help="source folder")
    p_move.add_argument("--dest", default="images", help="new folder name")
    p_move.add_argument("--exts", default="jpg",
                        help="extensions, comma-separated (default: jpg)")
    p_move.add_argument("--recursive", action="store_true",
                        help="search subfolders")
    p_move.add_argument("--dry-run", action="store_true",
                        help="preview only, move nothing")

    p_emails = sub.add_parser("emails", help="Extract emails from .txt file(s)")
    p_emails.add_argument("--src", required=True,
                          help=".txt file or folder of .txt files")

    p_scrape = sub.add_parser("scrape", help="Scrape webpage titles")
    p_scrape.add_argument("--urls", nargs="+", default=["https://www.codealpha.tech"],
                          help="one or more URLs")

    p_org = sub.add_parser("organize", help="Organize a folder by file type")
    p_org.add_argument("--src", required=True, help="folder to organize")
    p_org.add_argument("--dry-run", action="store_true",
                       help="preview only, move nothing")

    return parser


def main():
    args = sys.argv[1:]
    if args:
        parser = build_parser()
        parsed = parser.parse_args(args)
        if parsed.command == "move":
            exts = tuple(e.strip() for e in parsed.exts.split(",") if e.strip())
            move_images(parsed.src, parsed.dest, exts,
                        parsed.recursive, parsed.dry_run)
        elif parsed.command == "emails":
            extract_emails(parsed.src)
        elif parsed.command == "scrape":
            scrape_titles(parsed.urls)
        elif parsed.command == "organize":
            organize_folder(parsed.src, parsed.dry_run)
        else:
            parser.print_help()
    else:
        menu_loop()


if __name__ == "__main__":
    main()
