# API Connector

A Claude Code plugin that turns a plain English request into a Python automation between apps, using their API documentation. It writes tests against mock APIs first, then fixes its code until they pass.

Work in progress: it does not yet remember sent events, run on a schedule or deploy to a server.

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env   # then fill in your own values
.venv\Scripts\python -m pytest
```

## Use

Run this from the project folder:

```powershell
claude --plugin-dir .\plugin
```

Then type, for example:

```
/api-connector:automate notify me when there is an earthquake above magnitude 5
```

## What is inside

- `plugin/`: the instructions Claude follows and the script that controls the test loop
- `automations/`: the automation scripts
- `tests/`: tests and the mock API
