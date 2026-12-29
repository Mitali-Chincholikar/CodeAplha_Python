"""
TASK 3 - Task Automation with Python Scripts (CodeAlpha)

A fully working automation toolkit. It does ALL THREE automation ideas
from the task, selected from a menu:

  1. Move all .jpg files from one folder into a new folder
  2. Extract all email addresses from a .txt file and save them
  3. Scrape the title of a fixed webpage and save it

Extra features:
- Works on the whole directory tree (optional), not just the top folder
- Case-insensitive email extraction with a proper regex
- Saves emails and scraped titles to clearly named output files
- Full input validation and clear error messages
- Uses only the standard library (os, shutil, re, urllib) - no installs

Key concepts: os, shutil, re, urllib, file handling.
Run:  python3 task_automation.py
"""

import os
import re
import shutil
import urllib.request

EMAIL_REGEX = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
)

OUTPUT_EMAILS = "extracted_emails.txt"
OUTPUT_TITLE = "scraped_title.txt"


# ---------------------------------------------------------------------------
# Option 1: Move all .jpg files from a folder to a new folder
# ---------------------------------------------------------------------------

def move_jpg_files():
    print("\n--- MOVE ALL .JPG FILES TO A NEW FOLDER ---")

    source = input("Enter the folder that contains the .jpg files: ").strip()
    if not os.path.isdir(source):
        print(f"Folder not found: {source}")
        return

    dest_name = input(
        "Enter the name of the NEW folder to create (default: jpg_files): "
    ).strip() or "jpg_files"
    dest = os.path.join(source, dest_name)

    # Create the new folder if it does not exist yet
    if os.path.exists(dest):
        overwrite = input(f"'{dest_name}' already exists. Reuse it? (y/n): ").strip().lower()
        if overwrite != "y":
            return
    else:
        os.makedirs(dest)
        print(f"Created folder: {dest}")

    deep = input("Search inside subfolders too? (y/n): ").strip().lower()
    moved = 0

    if deep == "y":
        for root, _, files in os.walk(source):
            if os.path.abspath(root) == os.path.abspath(dest):
                continue
            for filename in files:
                if filename.lower().endswith(".jpg"):
                    src_path = os.path.join(root, filename)
                    shutil.move(src_path, os.path.join(dest, filename))
                    print(f"Moved: {src_path}")
                    moved += 1
    else:
        for filename in os.listdir(source):
            if filename.lower().endswith(".jpg"):
                src_path = os.path.join(source, filename)
                if os.path.isfile(src_path):
                    shutil.move(src_path, os.path.join(dest, filename))
                    print(f"Moved: {src_path}")
                    moved += 1

    print(f"\nDone. {moved} .jpg file(s) moved to: {dest}")


# ---------------------------------------------------------------------------
# Option 2: Extract all email addresses from a .txt file
# ---------------------------------------------------------------------------

def extract_emails():
    print("\n--- EXTRACT EMAIL ADDRESSES FROM A .TXT FILE ---")

    source = input("Enter the .txt file to read: ").strip()
    if not os.path.isfile(source):
        print(f"File not found: {source}")
        return

    try:
        with open(source, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
    except OSError as error:
        print(f"Could not read the file: {error}")
        return

    emails = sorted(set(EMAIL_REGEX.findall(content)))

    if not emails:
        print("No email addresses were found in that file.")
        return

    try:
        with open(OUTPUT_EMAILS, "w", encoding="utf-8") as f:
            for email in emails:
                f.write(email + "\n")
    except OSError as error:
        print(f"Could not write the output file: {error}")
        return

    print(f"Found {len(emails)} unique email address(es):")
    for email in emails:
        print(f"  {email}")
    print(f"\nSaved to: {os.path.abspath(OUTPUT_EMAILS)}")


# ---------------------------------------------------------------------------
# Option 3: Scrape the title of a webpage and save it
# ---------------------------------------------------------------------------

def scrape_title():
    print("\n--- SCRAPE THE TITLE OF A WEBPAGE ---")

    url = input(
        "Enter the webpage URL (default: https://www.codealpha.tech): "
    ).strip() or "https://www.codealpha.tech"

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        # Standard library only - no pip install needed
        with urllib.request.urlopen(url, timeout=15) as response:
            html = response.read().decode("utf-8", errors="ignore")
    except Exception as error:
        print(f"Could not fetch the webpage: {error}")
        return

    match = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
    if not match:
        print("No <title> tag was found on that page.")
        return

    title = " ".join(match.group(1).split()).strip()

    try:
        with open(OUTPUT_TITLE, "w", encoding="utf-8") as f:
            f.write(f"URL: {url}\nTitle: {title}\n")
    except OSError as error:
        print(f"Could not write the output file: {error}")
        return

    print(f"Webpage : {url}")
    print(f"Title   : {title}")
    print(f"\nSaved to: {os.path.abspath(OUTPUT_TITLE)}")


# ---------------------------------------------------------------------------
# Menu
# ---------------------------------------------------------------------------

def show_menu():
    print("\n" + "=" * 45)
    print("     TASK AUTOMATION WITH PYTHON SCRIPTS")
    print("=" * 45)
    print("1. Move all .jpg files to a new folder")
    print("2. Extract email addresses from a .txt file")
    print("3. Scrape the title of a webpage")
    print("0. Exit")
    print("=" * 45)


def main():
    actions = {
        "1": move_jpg_files,
        "2": extract_emails,
        "3": scrape_title,
    }

    print("CodeAlpha - Task Automation Scripts")

    while True:
        show_menu()
        choice = input("Choose an option (0-3): ").strip()

        if choice == "0":
            print("Bye!")
            break
        action = actions.get(choice)
        if action:
            try:
                action()
            except Exception as error:
                # Never crash - report and keep the menu alive
                print(f"Something went wrong: {error}")
        else:
            print("Invalid choice. Please enter a number from 0 to 3.")


if __name__ == "__main__":
    main()
