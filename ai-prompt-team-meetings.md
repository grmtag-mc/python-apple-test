# AI Prompt: Team Meetings by Project (macOS, no Google API)

Edit **Section 1** below (your team, projects, and calendar URLs), then paste the
entire prompt into your AI engine (Claude, ChatGPT, etc.). Everything after the
line is the prompt.

---

You are an expert macOS Python developer. Write a complete, ready-to-run
Python 3 script for my Mac, plus installation and scheduling instructions.
Follow every requirement below exactly.

**IMPORTANT CONSTRAINT: Do NOT use the Google Calendar API or any Google API.**
API access is restricted in my company's Google Workspace. Instead, read each
calendar through its iCal (.ics) subscription URL — a plain HTTPS download that
every public Google Workspace calendar exposes (Google Calendar > Settings >
[calendar] > "Integrate calendar" > "Public address in iCal format", or the
"Secret address in iCal format" for a calendar shared privately with me).

## 1. My team and projects (I will edit this section before submitting)

Team members and the iCal URL for each person's calendar:

- Alice Smith — https://calendar.google.com/calendar/ical/alice%40marketcheck.com/public/basic.ics
- Bob Jones — https://calendar.google.com/calendar/ical/bob%40marketcheck.com/public/basic.ics
- Carol Lee — https://calendar.google.com/calendar/ical/carol%40marketcheck.com/public/basic.ics
- Dan Park — https://calendar.google.com/calendar/ical/dan%40marketcheck.com/public/basic.ics

Projects, the people assigned to each project, and the keywords that identify
the project in a calendar entry. **This is a many-to-many relationship:** one
person can belong to several projects, and every project can have several
people. The same structure must be preserved in the script's configuration.

- **Project X** — members: Alice Smith, Bob Jones, Carol Lee — keywords: "project x", "projx"
- **Project Apollo** — members: Bob Jones, Dan Park — keywords: "apollo"
- **Data Pipeline** — members: Alice Smith, Dan Park — keywords: "pipeline", "etl"

## 2. How to associate a meeting with a person and a project

The topic and content of the calendar entry explain the association. A calendar
event counts as a meeting for team member M on project P only when ALL of the
following are true:

1. The event appears on M's calendar (fetched from M's iCal URL above), and
2. M is listed as a member of P in Section 1, and
3. At least one of P's keywords appears, case-insensitively, in the event's
   title (SUMMARY) or its content/description (DESCRIPTION).

If an event's text matches the keywords of more than one project, list it under
every matching project. Events on a team member's calendar that match no
project keywords go into a final section called "Other meetings" so I can spot
keywords I should add to the configuration.

## 3. How to summarize the meetings

Group the report by project. The same meeting usually appears on several team
members' calendars — treat events that share the same iCal UID (or, if UID is
missing, the same title and start time) as ONE meeting, and produce a single
line entry for it showing: which team member calendars it was found on, the
name of the meeting, the date of the meeting, and the time of the meeting
(start–end, in my Mac's local time zone).

For example, if three members of my team are meeting on Project X, the report
must contain one entry like:

    == Project X (1 meeting) ==
    2026-07-06  10:00-11:00  "Project X weekly sync"
                calendars: Alice Smith, Bob Jones, Carol Lee

Within each project, sort meetings by date, then time. Start each project
section with the project name and the number of meetings. Start the whole
report with a header stating the date range covered and when the report was
generated.

## 4. Where the report must go: the macOS Notes app

After building the report as plain text, the script must store it in the
**Notes application on my Mac** by running AppleScript through `osascript`
(the `subprocess` module). Requirements:

- Put the note in a Notes folder named "Team Meetings"; create the folder
  first if it does not exist.
- Title the note "Team meetings by project — week of <first date covered>".
- The note body is the full report. Escape the text safely for AppleScript
  (or pass it via `osascript` arguments) so quotes in meeting names cannot
  break the script.
- Also save a plain-text backup copy to ~/TeamMeetings/reports/ with the date
  in the file name, creating directories as needed.

## 5. Time window

Each run must cover the 7 days ahead: from the moment the script runs through
7 × 24 hours later. Recurring events must be expanded so every occurrence
inside the window is included (use the `recurring-ical-events` library with
`icalendar`).

## 6. Automatic schedule: every Friday at 3:00 pm

Provide a macOS launchd LaunchAgent so the script runs automatically every
Friday at 3:00 pm local time and reports on the 7 days ahead. Include:

- The complete .plist file (label like com.marketcheck.teammeetings) using
  StartCalendarInterval with Weekday 5, Hour 15, Minute 0, and StandardOutPath
  / StandardErrorPath pointing at log files in ~/TeamMeetings/logs/.
- The exact Terminal commands to install it: where to save the plist
  (~/Library/LaunchAgents/), how to load it with `launchctl`, and how to
  trigger one run immediately with `launchctl kickstart` to test it.
- A note that the Mac must be awake (or have a scheduled wake) at Friday 3 pm,
  and what happens if it is asleep.

## 7. Code quality requirements

- One single Python file I can save as team_meetings.py.
- Use only the Python standard library plus `requests`, `icalendar`, and
  `recurring-ical-events`; give me the exact `pip3 install` command.
- Put ALL of the Section 1 data (people, iCal URLs, projects, memberships,
  keywords) in a clearly marked CONFIG section at the top of the script, as
  plain Python data structures, so I can edit the roster later without coming
  back to the AI. Keep the many-to-many structure: each project maps to a list
  of member names and a list of keywords; each person maps to a name and URL.
- If a calendar URL cannot be fetched or parsed, print a clear warning naming
  the person and continue with the other calendars — never crash the whole run.
- Handle all-day events (show "all day" instead of a time range) and convert
  event times to the Mac's local time zone.
- No passwords, tokens, or API keys anywhere in the script.
- Add a `--dry-run` flag that prints the report to the terminal without
  writing to Notes, for testing.

## 8. What to give me back

Return, in this order: (1) the complete Python script, (2) the complete
launchd .plist file, and (3) numbered step-by-step setup instructions covering
the pip install, saving the script, testing with --dry-run, and installing the
Friday 3 pm schedule.
