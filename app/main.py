from datetime import datetime

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse

from app.db import RemediationSession, SessionLocal, init_db
from app.devin import create_devin_session

load_dotenv()

app = FastAPI(title="Superset Devin Remediator")


@app.on_event("startup")
def startup():
    init_db()


def save_record(issue_number, issue_title, trigger_type, devin_response):
    db = SessionLocal()
    record = RemediationSession(
        issue_number=issue_number,
        issue_title=issue_title,
        trigger_type=trigger_type,
        session_id=devin_response.get("session_id"),
        devin_url=devin_response.get("url"),
        status="created",
        success_signal="pr_expected",
        created_at=datetime.utcnow(),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    output = {
        "issue_number": record.issue_number,
        "issue_title": record.issue_title,
        "trigger_type": record.trigger_type,
        "session_id": record.session_id,
        "devin_url": record.devin_url,
        "status": record.status,
        "success_signal": record.success_signal,
        "created_at": record.created_at.isoformat(),
    }

    db.close()
    return output


@app.get("/", response_class=HTMLResponse)
def dashboard():
    db = SessionLocal()
    records = db.query(RemediationSession).order_by(RemediationSession.created_at.desc()).all()
    db.close()

    total = len(records)
    created = len([r for r in records if r.status == "created"])
    pr_expected = len([r for r in records if r.success_signal == "pr_expected"])

    rows = ""
    for r in records:
        rows += f"""
        <tr>
          <td>#{r.issue_number}</td>
          <td>{r.issue_title}</td>
          <td>{r.trigger_type}</td>
          <td>{r.status}</td>
          <td>{r.success_signal}</td>
          <td><a href="{r.devin_url}" target="_blank">{r.session_id}</a></td>
          <td>{r.created_at}</td>
        </tr>
        """

    return f"""
    <html>
    <head>
      <title>Devin Remediation Dashboard</title>
      <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .metrics {{ display: flex; gap: 16px; margin-bottom: 24px; }}
        .card {{ border: 1px solid #ddd; padding: 16px; border-radius: 8px; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 10px; }}
        th {{ background: #f5f5f5; }}
      </style>
    </head>
    <body>
      <h1>Devin Remediation Dashboard</h1>

      <div class="metrics">
        <div class="card"><h3>Total Tasks</h3><p>{total}</p></div>
        <div class="card"><h3>Active/Created</h3><p>{created}</p></div>
        <div class="card"><h3>PR Expected</h3><p>{pr_expected}</p></div>
        <div class="card"><h3>Throughput</h3><p>{total} sessions launched</p></div>
      </div>

      <h2>Remediation Sessions</h2>
      <table>
        <tr>
          <th>Issue</th>
          <th>Title</th>
          <th>Trigger</th>
          <th>Status</th>
          <th>Success Signal</th>
          <th>Devin Session</th>
          <th>Created</th>
        </tr>
        {rows}
      </table>
    </body>
    </html>
    """


@app.post("/webhooks/github")
async def github_webhook(request: Request):
    payload = await request.json()

    if payload.get("action") != "labeled":
        return {"ignored": "not a labeled event"}

    label = payload.get("label", {}).get("name")
    if label != "devin-remediate":
        return {"ignored": f"label was {label}"}

    issue = payload["issue"]
    devin_response = create_devin_session(issue["number"], issue["title"])

    return JSONResponse(
        save_record(
            issue_number=issue["number"],
            issue_title=issue["title"],
            trigger_type="github_label_webhook",
            devin_response=devin_response,
        )
    )


@app.post("/demo/trigger/{issue_number}")
def demo_trigger(issue_number: int):
    issue_titles = {
        3: "Remove shell=True usage in scripts/cypress_run.py",
        4: "Enable Jinja2 autoescape in scripts/erd/erd.py",
        5: "Add timeout to requests.get in RELEASING/verify_release.py",
    }

    issue_title = issue_titles.get(issue_number, "Bandit remediation issue")
    devin_response = create_devin_session(issue_number, issue_title)

    return save_record(
        issue_number=issue_number,
        issue_title=issue_title,
        trigger_type="manual_demo_event",
        devin_response=devin_response,
    )


@app.get("/api/metrics")
def metrics():
    db = SessionLocal()
    records = db.query(RemediationSession).all()
    db.close()

    return {
        "total_sessions": len(records),
        "created_sessions": len([r for r in records if r.status == "created"]),
        "success_signals": {
            "pr_expected": len([r for r in records if r.success_signal == "pr_expected"])
        },
        "throughput": f"{len(records)} Devin sessions launched",
    }