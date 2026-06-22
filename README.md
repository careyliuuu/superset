# Superset Devin Remediator

An event-driven automation that uses the Devin API to remediate Apache Superset issues and track remediation progress through a lightweight observability dashboard.

---

## Overview

This project demonstrates how Devin can be integrated into an engineering workflow to automatically remediate security and code quality findings.

When an issue is created (or a webhook/event is received), the system:

1. Receives an event
2. Creates a Devin session through the Devin API
3. Tracks the remediation task
4. Records observable outputs
5. Displays status and metrics in a dashboard

This implementation was built against the Apache Superset repository and tested using Bandit-generated security findings.

---

## Architecture

```text
GitHub Issue / Security Finding
                │
                ▼
        FastAPI Event Handler
                │
                ▼
        Devin API Session
                │
                ▼
        Devin Performs Fix
                │
                ▼
      Pull Request Generated
                │
                ▼
      SQLite Tracking Database
                │
                ▼
      Dashboard + Metrics API
```

---

## Features

### Part 2 – Event-Driven Automation

✅ Triggered by an event

- GitHub webhook endpoint
- Manual demo trigger endpoint

✅ Programmatically initiates Devin sessions

- Uses Devin API
- Creates remediation sessions automatically

✅ Produces observable outputs

- Devin session links
- Pull requests
- Remediation records
- Status tracking

---

### Part 3 – Observability

The dashboard provides:

- Total remediation tasks
- Active/created sessions
- Success signals
- Throughput tracking
- Session history
- Trigger source
- Creation timestamps

Metrics are also available through a JSON endpoint.

Engineering leadership can quickly answer:

> "How many remediation tasks have been launched, what is their status, and are we producing pull requests?"

---

## Project Structure

```text
superset-devin-remediator/
│
├── app/
│   ├── main.py
│   ├── devin.py
│   ├── db.py
│   ├── models.py
│   └── templates/
│       └── dashboard.html
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env
└── README.md
```

---

## Setup

### 1. Create Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
python3 -m pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file:

```env
DEVIN_API_KEY=your_devin_api_key_here
```

---

## Running Locally

Start the application:

```bash
python3 -m uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000
```

---

## Demo Trigger

The project includes a demo endpoint that simulates incoming remediation events.

Example:

```bash
curl -X POST http://127.0.0.1:8000/demo/trigger/3
```

Example response:

```json
{
  "issue_number": 3,
  "status": "created",
  "session_id": "...",
  "devin_url": "..."
}
```

---

## Metrics Endpoint

Metrics can be retrieved through:

```text
http://127.0.0.1:8000/api/metrics
```

Example:

```json
{
  "total_sessions": 5,
  "created_sessions": 5,
  "success_signals": {
    "pr_expected": 5
  },
  "throughput": "5 Devin sessions launched"
}
```

---

## GitHub Webhook Endpoint

Webhook endpoint:

```text
POST /webhooks/github
```

Expected payload:

```json
{
  "issue": {
    "number": 123,
    "title": "Remove shell=True usage"
  }
}
```

Upon receipt:

1. A Devin session is created
2. Session metadata is stored
3. Dashboard metrics are updated

---

## Docker

Build and run:

```bash
docker compose up --build
```

Then open:

```text
http://127.0.0.1:8000
```

---

## Example Workflow

1. Security scanner creates a GitHub issue
2. Webhook triggers the application
3. Application creates a Devin session
4. Devin analyzes the repository
5. Devin generates a fix
6. Devin opens a pull request
7. Dashboard records the remediation task
8. Metrics provide visibility into throughput and progress

---

## Observability Outputs

### Dashboard

Provides:

- Total tasks
- Active tasks
- Success signals
- Throughput
- Session links
- Trigger source
- Status

### API Metrics

Provides:

- Total sessions launched
- Session status counts
- Success indicators
- Throughput summary

---

## Why Devin

Traditional scanners identify problems.

Devin closes the loop by:

- Reviewing issues
- Understanding repository context
- Implementing code changes
- Running validation
- Opening pull requests

This enables engineering teams to automate remediation workflows while maintaining human review and approval.