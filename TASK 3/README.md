# TASK 3 — Task Automation with Python Scripts

A fully working automation toolkit that does **all three** automation ideas
from the task, picked from a menu.

## How to run

```bash
python3 task_automation.py
```

Uses only the standard library (`os`, `shutil`, `re`, `urllib`) — **no
installs needed**.

## What it does

1. **Move all .jpg files** from a folder into a new folder
   - Optional recursive search through subfolders
   - Case-insensitive (`.jpg`, `.JPG`)
2. **Extract all email addresses** from a `.txt` file
   - Proper regex, duplicates removed, sorted output
   - Saved to `extracted_emails.txt`
3. **Scrape the title of a webpage** and save it
   - Fetches the page with `urllib` and parses the `<title>` tag
   - Saved to `scraped_title.txt`

All options have input validation and clear error messages, and the program
never crashes on bad input.

## Key concepts used

`os`, `shutil`, `re`, `urllib`, file handling.

## Notes

- Option 1 moves the files (uses `shutil.move`), creating the destination
  folder automatically.
- Option 3 needs internet access on the machine running it.
