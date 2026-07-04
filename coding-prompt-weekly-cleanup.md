# Coding Prompt: Weekly Mac Screenshot & Google Drive Organizer

**How to use this document:** Fill in every blank in **Section A** (your folders, projects,
and keywords). Then paste this entire document into an AI coding assistant (Claude, or any
capable model) — or hand it to a developer. It specifies a complete Python program for a
Mac, including safety rails and a user guide. Do not remove the fail-safe section: those
requirements are what keep the script from ever misfiling or losing your work.

---

## SECTION A — MY SETUP (fill this in before using the prompt)

### A1. Locations on my Mac

| Setting | My value | How to find it |
|---|---|---|
| Google Drive local folder | `~/Library/CloudStorage/GoogleDrive-__________@__________/My Drive` | Run `ls ~/Library/CloudStorage/` in Terminal |
| Screenshot locations to watch | `~/Desktop` and: __________ (any other folders inside Desktop or elsewhere) | Folders where screenshots pile up |
| Drive areas to tidy | e.g. the root of `My Drive`, `My Drive/Downloads dump`: __________ | Folders in Drive where loose files accumulate |
| Reports folder on Drive | `My Drive/_Cleanup Reports` (created if missing) | Where weekly summary documents are saved |
| Needs-Review folder on Drive | `My Drive/_Needs Review` (created if missing) | Where uncertain files are parked instead of guessed |

### A2. My project map (the contextual mapping)

> This table is the brain of the whole system. For each project, list the destination
> sub-folder and the words, phrases, and acronyms that reliably appear in that project's
> files or on screenshots about it. Include acronyms exactly as you use them (e.g. RC,
> FTB). More keywords = better matching. The generated program must store this map in a
> plain-text config file (`config.yaml`) that I can edit later without touching code.

| Project name | Destination sub-folder (inside My Drive) | Indicative words / phrases / acronyms | What does NOT belong (optional negative keywords) |
|---|---|---|---|
| EXAMPLE — Dealer Reports | `Projects/Dealer Reports` | RC, dealer, inventory count, VIN, listing, lot | personal, receipt |
| __________ | __________ | __________ | __________ |
| __________ | __________ | __________ | __________ |
| __________ | __________ | __________ | __________ |
| __________ | __________ | __________ | __________ |
| __________ | __________ | __________ | __________ |

*(Add as many rows as needed. Acronym note for the AI: acronyms like "RC" or "FTB" must
be matched as whole words, case-sensitively for all-caps acronyms, so that "RC" does not
match inside the word "search".)*

### A3. Ground rules

| Setting | My value |
|---|---|
| Folders that must NEVER be touched (shared folders, teammates' areas) | __________ |
| Minimum file age before it may be moved | 24 hours (change if desired: ______) |
| Weekly schedule | Every ______ (day) at ______ (time) |
| Scheduled runs start in which mode? | `preview` (report only — recommended for the first 2–3 weeks) / `apply` |
| Also organize non-screenshot images and PDFs found in watched folders? | yes / no |

---

## SECTION B — THE TASK (instructions to the AI / developer)

You are writing a production-quality Python 3.10+ command-line program for **macOS**
(Apple Silicon or Intel, macOS 14 or newer, including macOS Tahoe 26). The user is
non-technical: everything must work with copy-paste Terminal commands, and all
configuration lives in one human-editable `config.yaml` generated from Section A. The
user's Google Drive is available as a **local synced folder** via Google Drive for
Desktop — the program must interact with Drive ONLY through this local folder. **No
Google APIs, no cloud services, no network calls of any kind.** All content analysis
happens on-device.

Build one program, `tidy.py`, with three functions and four commands.

### Function 1 — Weekly screenshot organizer

1. Scan the watched folders from A1 (including sub-folders of Desktop) for screenshots:
   files matching macOS naming patterns (`Screenshot*.png`, `Screen Shot*.png`,
   `CleanShot*`, plus, if A3 says yes, other loose images/PDFs).
2. Determine each screenshot's **date**: parse it from the filename when present
   (macOS embeds it, e.g. `Screenshot 2026-07-04 at 2.14.31 PM.png`); otherwise use the
   file's creation date from filesystem metadata.
3. **Read the text in the image on-device** using Apple's built-in Vision framework
   OCR (`VNRecognizeTextRequest` via the `pyobjc` package). No image ever leaves the Mac.
4. Classify the screenshot against the Section A2 project map using the scoring rules in
   "Classification engine" below.
5. **Rename** it to `YYYY_MM_DD_ContentLabel.png` where:
   - `YYYY_MM_DD` is the screenshot date from step 2;
   - `ContentLabel` is the matched project's name (or its acronym) plus a short
     descriptor of 1–4 significant words drawn from the OCR text (e.g.
     `2026_07_04_RC_DealerInventorySummary.png`);
   - the label is sanitized to letters, digits, and underscores only, max 60 characters;
   - name collisions get a numeric suffix (`_2`, `_3`) — never overwrite an existing file.
6. **Move** the renamed file into the matched project's destination sub-folder inside the
   local Google Drive folder (Drive for Desktop then syncs it to the cloud
   automatically). Unmatched or low-confidence screenshots go to the Needs-Review folder,
   still renamed with their date (`YYYY_MM_DD_Unsorted_<originalname>`).

### Function 2 — Google Drive tidy-up (files and shortcuts)

1. Scan the Drive areas listed in A1 for loose files.
2. Classify each file using, in order: (a) filename and extension rules; (b) readable
   content — extract text from `.txt`/`.md` directly, from PDFs with `pypdf`, from
   `.docx` with `python-docx`; for images, the same on-device OCR as Function 1. Google
   Docs/Sheets/Slides appear locally as small `.gdoc`/`.gsheet`/`.gslides` stub files —
   classify those by filename only, and note that moving the stub within the Drive folder
   moves the real document in Drive (sharing links are preserved by a move).
3. Move matched files into their project sub-folder; ambiguous files go to Needs-Review;
   files matching a negative keyword for the otherwise-best project also go to
   Needs-Review, never force-filed.
4. **Shortcuts and links are handled specially and conservatively:** detect macOS
   aliases, symlinks, and Google Drive shortcut items. By default do NOT move them —
   list them in the report with their apparent target. Provide a config switch
   (`move_shortcuts: false` by default) the user can enable later. Never resolve a
   shortcut and act on its target file.
5. Never move anything out of, into, or within the protected folders from A3.

### Function 3 — Weekly summary document

After every run (preview or apply), write a plain-text report named
`YYYY_MM_DD_Cleanup_Summary.txt` into the Reports folder on Drive, written for a human:

- a dated header and whether this was a PREVIEW or an APPLIED run;
- every rename and move (or planned rename/move), one line each: original name and
  location → new name and destination, plus the matched project and the exact keywords
  that justified it;
- everything parked in Needs-Review and why (no match / tie between projects / negative
  keyword / shortcut);
- everything skipped and why (protected folder, too new, open/mid-sync);
- any errors, in plain English;
- closing counts: X files filed, Y need review, Z skipped.

### Commands

- `python3 tidy.py preview` — **the default and the only thing a bare run does.**
  Analyzes everything, writes the report, moves NOTHING.
- `python3 tidy.py apply` — performs the moves/renames from a fresh analysis, writes the
  report and the undo log.
- `python3 tidy.py undo` — reverses the most recent applied run completely (restores
  original names and locations) using the undo log; `undo --all` reverses everything the
  tool has ever done that is still reversible. Undo must verify each destination still
  exists before acting and report anything it could not restore.
- `python3 tidy.py schedule` — prints (and offers to install) a macOS `launchd` job for
  the weekly schedule in A3, running in the mode chosen in A3. Include the matching
  `unschedule` action.

### Classification engine (deterministic — no AI services)

- Score = weighted keyword hits: filename hits weigh 3, content/OCR hits weigh 1 each
  (capped so one repeated word can't dominate), whole-word matching, case-sensitive for
  all-caps acronyms (RC, FTB), case-insensitive otherwise.
- A file is confidently matched only when the top project's score is **both** above an
  absolute minimum **and** at least twice the runner-up's score. Otherwise → Needs-Review.
- The engine must ONLY file into folders that exist in the project map. It must never
  create new project folders, never delete, never overwrite, and never modify file
  contents. The only folders it may create are the Reports and Needs-Review folders and
  destination sub-folders explicitly listed in the map.

### Mandatory fail-safes (all of them — do not omit any)

1. **Preview/dry-run is the default mode.** Applying changes always requires the
   explicit `apply` command.
2. **Move-only, never delete.** No file is ever deleted, overwritten, or edited —
   including in name-collision handling.
3. **Confidence threshold + Needs-Review folder** as specified above: uncertainty routes
   to the user, never to a guess.
4. **Complete undo log**: every applied change appends a record (timestamp, original
   absolute path, new absolute path, project, matched keywords) to
   `~/Library/Application Support/DriveTidy/undo_log.jsonl`, enabling full reversal at
   any later date.
5. **Protected folders** (A3) are excluded from scanning, matching, and destinations.
6. **File-age gate**: files newer than the A3 threshold are skipped (protects files still
   in use and files mid-sync).
7. **Sync safety**: skip files that changed within the last few minutes, Drive
   placeholder/partial downloads, and hidden/system files (`.DS_Store`, `.tmp`,
   anything starting with `.`).
8. **Shortcut conservatism** as specified in Function 2, step 4.
9. **Crash safety**: perform each move atomically and write the undo record BEFORE the
   move; if interrupted, a rerun must pick up cleanly with no duplicated or lost files.
10. **No network access anywhere in the code.** All processing is local; Drive for
    Desktop alone handles syncing.

### Technical requirements

- Python 3.10+; dependencies limited to: `pyobjc` (Vision OCR), `pypdf`, `python-docx`,
  `PyYAML`. Everything else standard library. Provide a `requirements.txt`.
- All settings in `config.yaml`, generated pre-filled from Section A, with comments
  explaining every field so the user can edit the project map without help.
- Clear console output; a `--verbose` flag for troubleshooting.
- Code must be organized, commented, and include unit tests for the classification
  engine (keyword scoring, acronym whole-word matching, tie → Needs-Review) and for the
  date-parsing and rename-sanitization logic, runnable with `python3 -m pytest`.

### Deliverable 2 — USER GUIDE (`USER_GUIDE.md`)

Written for a non-programmer, with copy-paste commands:

1. **One-time setup**: installing Python 3 on a Mac; `pip3 install -r requirements.txt`;
   granting Terminal access to Desktop/Documents when macOS asks (System Settings →
   Privacy & Security → Files and Folders), and what the permission prompts look like.
2. **First run walkthrough**: run `preview`, where to find the report on Drive, how to
   read it, how to adjust keywords in `config.yaml` when something matched wrongly, then
   run `apply` when satisfied.
3. **Editing the project map**: adding a project, adding/removing keywords and acronyms,
   adding negative keywords — with a worked example.
4. **Weekly automation**: setting up the schedule, switching a scheduled run from
   `preview` to `apply` after the trust period, and turning it off.
5. **Undo**: exactly how to reverse the last run or all runs.
6. **Troubleshooting table**: OCR returns no text; "operation not permitted" (grant Full
   Disk Access); Drive folder not found (Drive for Desktop not running); a file was
   filed to the wrong project (undo it, refine keywords, rerun preview).

### Acceptance checklist (verify before delivering)

- [ ] A bare/default run changes nothing on disk and produces a report.
- [ ] Renames follow `YYYY_MM_DD_ContentLabel.ext` with sanitized labels and no overwrites.
- [ ] A tie between two projects lands in Needs-Review, not a project folder.
- [ ] Acronym "RC" does not match the word "search"; "FTB" matches only as a whole word.
- [ ] `undo` after `apply` restores every file to its original name and location.
- [ ] Protected folders and sub-24-hour files are untouched in all modes.
- [ ] Shortcuts/aliases are reported, not moved, with `move_shortcuts: false`.
- [ ] The summary document appears in the Drive Reports folder after every run.
- [ ] No code path performs a network request or deletes a file.
