import os
import requests

DEVIN_API_URL = "https://api.devin.ai/v1/sessions"


def create_devin_session(
    issue_number: int, issue_title: str, repo: str = "careyliuuu/superset"
) -> dict:
    api_key = os.environ["DEVIN_API_KEY"]

    prompt = f"""
Repository: {repo}

Please remediate GitHub Issue #{issue_number}: "{issue_title}".

The issue was created from a Bandit static analysis finding.

Requirements:
- Review the GitHub issue for full context
- Implement the remediation
- Preserve existing behavior
- Run relevant validation or tests
- Open a pull request against my fork
- Comment with a summary of the changes made
"""

    response = requests.post(
        DEVIN_API_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={"prompt": prompt},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()
