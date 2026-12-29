# TASK 3 — Task Automation with Python Scripts (Advanced)

A complete automation toolkit that does **all three** required ideas plus a
bonus organizer, available both interactively (menu) and from the
**command line**.

## How to run

Interactive menu:

```bash
python3 task_automation.py
```

Command line:

```bash
python3 task_automation.py --help
python3 task_automation.py move   --src photos --dest images --recursive
python3 task_automation.py emails --src notes.txt
python3 task_automation.py scrape --urls https://example.com
python3 task_automation.py organize --src Downloads --dry-run
```

Standard library only (`os`, `shutil`, `re`, `urllib`, `argparse`) —
**no installs needed**.

## Features

1. **Move image files** (default `.jpg`; custom extensions supported)
   - recursive search, dry-run preview, duplicate-name handling (`x(1).jpg`),
     move log
2. **Extract email addresses** from a `.txt` file or a whole folder of them
   - regex validation, duplicate removal, per-domain occurrence counts,
     plain-text + CSV report
3. **Scrape webpage titles** (+ meta description)
   - multiple URLs, retries with backoff, browser-like user agent,
     JSON + text output, per-URL success/failure status
4. **BONUS: Organize a folder by file type** — files moved into
   extension folders, with dry-run support

Every action is logged to `automation_log.txt`.

## Key concepts used

`os`, `shutil`, `re`, `urllib`, `argparse`, file handling.

## Notes

- Option 3 (scraping) needs internet access on the machine running it.
- Use `--dry-run` to preview a move/organize without changing anything.
