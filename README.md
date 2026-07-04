# python-apple-test
Testing how to code in Python for Apple Computers

## Team meetings by project — AI prompt kit (no Google API)

Google API access is restricted in the company Workspace, so this kit takes a
different route: each public Workspace calendar exposes an iCal (.ics)
subscription address that is a plain HTTPS download — no API and no
credentials. You give an AI engine a carefully written prompt, and it
generates the Python script that runs on your Mac.

**Files:**

- **`ai-prompt-team-meetings.md`** — the prompt. Edit Section 1 (team members
  and their iCal calendar addresses; projects with their assigned people and
  keywords — a many-to-many mapping), then paste the whole thing into Claude,
  ChatGPT, or another AI engine. It returns a single-file Python script that:
  - reads every team member's calendar for the 7 days ahead,
  - associates each meeting with people and projects using the meeting's
    title/description keywords plus the project membership list,
  - collapses a meeting shared by several teammates into one line entry
    showing the team member calendars, meeting name, date, and time,
  - stores the report as a new note in the macOS **Notes** app (folder
    "Team Meetings") with a plain-text backup on disk,
  - comes with a launchd schedule that runs it automatically **every Friday
    at 3:00 pm** for the week ahead.
- **`Team-Meetings-Prompt-How-To-Guide.docx`** — the Word document that walks
  through collecting the iCal addresses, customizing and running the prompt,
  testing the script, turning on the Friday schedule, and reading the
  resulting report. The full prompt is included as Appendix A.
