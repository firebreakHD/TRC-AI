"""Reuse successful smoke checks only when their inputs are byte-identical.

Used by manual CI dispatch after fixing an independent DEV browser check.
The remaining checks still run normally; tags and ordinary full dispatches
do not use this path.
"""
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def command(*args):
    return subprocess.check_output(args, text=True)


def main(run_id):
    if not re.fullmatch(r"[0-9]{1,20}", run_id):
        raise ValueError("A numeric previous CI run ID is required")
    repo = os.environ["GITHUB_REPOSITORY"]
    current = os.environ["GITHUB_SHA"]
    previous = json.loads(command("gh", "api", f"repos/{repo}/actions/runs/{run_id}"))
    assert previous["status"] == "completed" and previous["path"] == ".github/workflows/ci.yml"
    revision = previous["head_sha"]
    assert re.fullmatch(r"[0-9a-f]{40}", revision)
    subprocess.run(("git", "merge-base", "--is-ancestor", revision, current), check=True)
    subprocess.run(("git", "diff", "--exit-code", revision, current, "--",
                    "trc_ai", "trc_ai_next/config.yaml", "custom_components", "contracts", "tests",
                    ":(exclude)tests/dev_tau.py", ":(exclude)tests/ci_resume.py"), check=True)
    jobs = json.loads(command("gh", "api", f"repos/{repo}/actions/runs/{run_id}/jobs?per_page=100"))["jobs"]
    required = {
        "Chrome, Assist, API, migration, knowledge and backup restore",
        "Exercise Phase B and Daily Briefing through API and Chromium",
    }
    valid = any(job["name"] == "linux-amd64" and
                required <= {step["name"] for step in job["steps"] if step["conclusion"] == "success"}
                for job in jobs)
    assert valid, "The previous run did not pass all checks selected for reuse"
    print(f"Reused successful smoke and Phase B checks from {previous['html_url']} ({revision}).")
    print("Runtime, add-on version, integrations, contracts and those test inputs are byte-identical.")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a") as output:
        output.write("validated=true\n")


if __name__ == "__main__":
    main(sys.argv[1])
