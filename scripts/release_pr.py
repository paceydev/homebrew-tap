#!/usr/bin/env python3
"""Open or resume a verified update's PR and merge only its tested head."""
import json
import os
import re
import subprocess
import time


VERIFIED = {
    "gitforge-mcp": "Verified release attestations and four archive checksums.",
    "snorq": "Verified the signed update feed and the disk image's checksum.",
}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True).strip()


def api(path, *args):
    return json.loads(gh("api", f"repos/{os.environ['GH_REPO']}/{path}", *args))


def validate(pr, repo, branch, sha, base):
    require(pr["state"] == "open" and not pr["draft"], "PR closed or draft")
    require(pr["user"]["login"] == "github-actions[bot]", "Unexpected PR author")
    for side, ref, commit in [("head", branch, sha), ("base", "main", base)]:
        target = pr[side]
        require(target["repo"]["full_name"] == repo and target["ref"] == ref
                and target["sha"] == commit, f"Unexpected PR {side}")


def release(version, tree, name="gitforge-mcp"):
    repo = os.environ["GH_REPO"]
    base = os.environ["GITHUB_SHA"]
    require(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version), "Invalid version")
    branch = f"codex/{name}-{version}"
    commit = api(f"commits/{branch}")
    sha = commit["sha"]
    require(commit["commit"]["tree"]["sha"] == tree and
            [p["sha"] for p in commit["parents"]] == [base],
            "Branch differs from the verified update or main moved")

    # A maintainer closing the PR is a stop signal, even on the next hourly run.
    prs = api("pulls", "--method", "GET", "-f", "state=all", "-f",
              f"head={repo.split('/')[0]}:{branch}")
    require(len(prs) <= 1, "Ambiguous release PR history")
    if prs:
        pr = prs[0]
    else:
        pr = api("pulls", "-f", f"head={branch}", "-f", "base=main",
                 "-f", f"title=Update {name} to {version}",
                 "-f", f"body={VERIFIED[name]} Formula CI must pass before automatic merge.")
    validate(pr, repo, branch, sha, base)
    number = str(pr["number"])
    print(pr["html_url"], flush=True)

    # Bot pushes do not start push CI. Explicit dispatch uses the tested branch
    # even when GitHub requires approval for automatic pull_request runs.
    run = api("actions/workflows/ci.yml/dispatches", "-H",
              "X-GitHub-Api-Version: 2026-03-10", "-f", f"ref={branch}")
    run_id = str(run["workflow_run_id"])
    subprocess.run(["gh", "run", "watch", run_id, "--interval", "30", "--exit-status"],
                   check=True)
    result = api(f"actions/runs/{run_id}")
    require(result["head_sha"] == sha and result["head_branch"] == branch
            and result["conclusion"] == "success", "Wrong or unsuccessful CI run")

    # Wait for GitHub to finish recording checks and computing mergeability.
    for _ in range(20):
        pr = api(f"pulls/{number}")
        validate(pr, repo, branch, sha, base)
        if pr["mergeable_state"] == "clean":
            break
        time.sleep(15)
    else:
        raise SystemExit("PR blocked. Inspect checks and branch protection.")
    checks = json.loads(gh("pr", "checks", number, "--json", "name,state"))
    require(any(c["name"] == "gate" for c in checks)
            and all(c["state"] == "SUCCESS" for c in checks),
            "Missing gate or unsuccessful PR checks")
    require(api("branches/main")["commit"]["sha"] == base, "Main moved")
    # GitHub enforces the SHA precondition and strict branch rules atomically.
    merged = api(f"pulls/{number}/merge", "--method", "PUT", "-f", f"sha={sha}",
                 "-f", "merge_method=merge")
    require(merged["merged"], "GitHub did not merge the PR")
    print(f"Merged #{number} at {merged['sha']}")


if __name__ == "__main__":
    release(os.environ["VERSION"], os.environ["TREE"], os.environ.get("NAME", "gitforge-mcp"))
