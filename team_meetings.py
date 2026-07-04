#!/usr/bin/env python3
"""Pull your team's meetings from Google Calendar and group them by project.

Reads each team member's calendar (any calendar that is public or shared
with you inside your Google Workspace domain), matches meeting titles
against per-project keywords from config.yaml, and prints a report like:

    == Project X ==
    2026-07-06  10:00-11:00  "Project X weekly sync"
                calendars: alice@company.com, bob@company.com, carol@company.com

The same meeting appearing on several teammates' calendars is collapsed
into one entry that lists every calendar it was found on.

Usage:
    python team_meetings.py                    # next 7 days
    python team_meetings.py --days 30          # next 30 days
    python team_meetings.py --csv report.csv   # also write a CSV
    python team_meetings.py --config other.yaml

Authentication (one of):
  * OAuth (default): put an OAuth client file at credentials.json
    (Google Cloud Console -> APIs & Services -> Credentials -> OAuth client
    ID, type "Desktop app"). First run opens a browser; the token is cached
    in token.json.
  * Service account: pass --service-account key.json. The service account
    needs domain-wide delegation, or the calendars must be shared with it.
"""

import argparse
import csv
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml
from google.auth.transport.requests import Request
from google.oauth2 import service_account
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]
TOKEN_FILE = "token.json"
CREDENTIALS_FILE = "credentials.json"
UNCATEGORIZED = "Uncategorized"


def get_credentials(service_account_file=None, impersonate=None):
    """Return Google API credentials via service account or cached OAuth."""
    if service_account_file:
        creds = service_account.Credentials.from_service_account_file(
            service_account_file, scopes=SCOPES
        )
        if impersonate:
            creds = creds.with_subject(impersonate)
        return creds

    creds = None
    if Path(TOKEN_FILE).exists():
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    elif not creds or not creds.valid:
        if not Path(CREDENTIALS_FILE).exists():
            sys.exit(
                f"No {CREDENTIALS_FILE} found. Download an OAuth 'Desktop app' "
                "client from the Google Cloud Console, or use --service-account."
            )
        flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
        creds = flow.run_local_server(port=0)
    Path(TOKEN_FILE).write_text(creds.to_json())
    return creds


def load_config(path):
    with open(path) as f:
        config = yaml.safe_load(f)
    for key in ("team", "projects"):
        if not config.get(key):
            sys.exit(f"config error: '{key}' section is missing or empty in {path}")
    return config


def fetch_events(service, calendar_id, time_min, time_max):
    """Fetch all events on one calendar in the window; [] if inaccessible."""
    events, page_token = [], None
    while True:
        try:
            resp = (
                service.events()
                .list(
                    calendarId=calendar_id,
                    timeMin=time_min.isoformat(),
                    timeMax=time_max.isoformat(),
                    singleEvents=True,
                    orderBy="startTime",
                    pageToken=page_token,
                )
                .execute()
            )
        except HttpError as err:
            print(
                f"warning: cannot read calendar {calendar_id} "
                f"({err.resp.status}) — is it shared with you or public?",
                file=sys.stderr,
            )
            return []
        events.extend(resp.get("items", []))
        page_token = resp.get("nextPageToken")
        if not page_token:
            return events


def match_project(event, projects):
    """Return the first project whose keywords appear in the event's text."""
    text = " ".join(
        filter(None, [event.get("summary"), event.get("description")])
    ).lower()
    for project, keywords in projects.items():
        if any(kw.lower() in text for kw in keywords or []):
            return project
    return UNCATEGORIZED


def event_when(event):
    """Return (date, time_range) strings; all-day events have no time."""
    start = event["start"].get("dateTime") or event["start"].get("date")
    end = event["end"].get("dateTime") or event["end"].get("date")
    if "dateTime" in event["start"]:
        s, e = datetime.fromisoformat(start), datetime.fromisoformat(end)
        return s.strftime("%Y-%m-%d"), f"{s.strftime('%H:%M')}-{e.strftime('%H:%M')}"
    return start, "all day"


def collect_meetings(service, config, time_min, time_max):
    """Return {project: {dedupe_key: meeting_dict}} across all team calendars."""
    projects = config["projects"]
    grouped = defaultdict(dict)
    for member in config["team"]:
        for event in fetch_events(service, member, time_min, time_max):
            if event.get("status") == "cancelled" or not event.get("summary"):
                continue
            date, time_range = event_when(event)
            # The same meeting shares an iCalUID across attendee calendars.
            key = event.get("iCalUID") or f"{event.get('summary')}|{date}|{time_range}"
            meeting = grouped[match_project(event, projects)].setdefault(
                key,
                {
                    "name": event["summary"],
                    "date": date,
                    "time": time_range,
                    "calendars": [],
                },
            )
            if member not in meeting["calendars"]:
                meeting["calendars"].append(member)
    return grouped


def print_report(grouped, project_order):
    ordered = [p for p in project_order if p in grouped]
    if UNCATEGORIZED in grouped:
        ordered.append(UNCATEGORIZED)
    if not ordered:
        print("No meetings found in the requested window.")
        return
    for project in ordered:
        meetings = sorted(
            grouped[project].values(), key=lambda m: (m["date"], m["time"])
        )
        print(f"\n== {project} ({len(meetings)} meeting(s)) ==")
        for m in meetings:
            print(f"  {m['date']}  {m['time']:<13} \"{m['name']}\"")
            print(f"              calendars: {', '.join(m['calendars'])}")


def write_csv(grouped, path):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["project", "team_member_calendar", "meeting", "date", "time"])
        for project, meetings in grouped.items():
            for m in meetings.values():
                for calendar in m["calendars"]:
                    writer.writerow([project, calendar, m["name"], m["date"], m["time"]])
    print(f"\nCSV written to {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default="config.yaml", help="config file path")
    parser.add_argument("--days", type=int, default=7, help="days ahead to scan")
    parser.add_argument("--csv", metavar="FILE", help="also write the report as CSV")
    parser.add_argument(
        "--service-account", metavar="KEY_JSON", help="service account key file"
    )
    parser.add_argument(
        "--impersonate",
        metavar="EMAIL",
        help="user to impersonate (service account with domain-wide delegation)",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    creds = get_credentials(args.service_account, args.impersonate)
    service = build("calendar", "v3", credentials=creds)

    now = datetime.now(timezone.utc)
    time_max = now + timedelta(days=args.days)
    print(
        f"Scanning {len(config['team'])} team calendar(s), "
        f"{now.date()} to {time_max.date()} ..."
    )
    grouped = collect_meetings(service, config, now, time_max)
    print_report(grouped, list(config["projects"]))
    if args.csv:
        write_csv(grouped, args.csv)


if __name__ == "__main__":
    main()
