# python-apple-test
Testing how to code in Python for Apple Computers

## Team meetings by project (`team_meetings.py`)

Pulls upcoming meetings from your team members' Google Workspace calendars
(any calendar that is public in the domain or shared with you), groups them
by project based on keywords in the meeting title/description, and prints a
report showing each meeting's name, date, time, and which team members'
calendars it appears on. A meeting shared by several teammates shows up as
a single entry listing all of their calendars.

### Setup

1. Install dependencies:

   ```
   pip install -r requirements.txt
   ```

2. Create your config:

   ```
   cp config.example.yaml config.yaml
   ```

   Edit `config.yaml` to list your team members' email addresses and your
   projects with the keywords that identify them.

3. Set up Google API access (pick one):

   * **OAuth (simplest):** In the [Google Cloud Console](https://console.cloud.google.com/),
     enable the Google Calendar API, create an OAuth client ID of type
     "Desktop app", and save the downloaded file as `credentials.json` next
     to the script. The first run opens a browser to sign in; the token is
     cached in `token.json`.
   * **Service account:** Create a service account key and run with
     `--service-account key.json`. Use `--impersonate you@company.com` if
     the service account has domain-wide delegation; otherwise the
     calendars must be shared directly with the service account's address.

### Usage

```
python team_meetings.py                  # next 7 days
python team_meetings.py --days 30        # next 30 days
python team_meetings.py --csv report.csv # also export a CSV
```

Example output:

```
== Project X (2 meeting(s)) ==
  2026-07-06  10:00-11:00   "Project X weekly sync"
              calendars: alice@marketcheck.com, bob@marketcheck.com, carol@marketcheck.com
  2026-07-08  14:00-14:30   "ProjX design review"
              calendars: alice@marketcheck.com, carol@marketcheck.com
```

Meetings that match no project keywords are listed under **Uncategorized**
at the end, so you can spot keywords worth adding to the config.
