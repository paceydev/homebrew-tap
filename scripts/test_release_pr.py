"""Exercise the updater with simulated GitHub responses, without a token."""
import json
import subprocess
import unittest
from unittest.mock import patch

import release_pr


class ReleasePR(unittest.TestCase):
    def setUp(self):
        self.branch = "codex/gitforge-mcp-1.2.3"
        repo = {"full_name": "example/tap"}
        self.pr = {
            "number": 7, "state": "open", "draft": False, "html_url": "PR 7",
            "user": {"login": "github-actions[bot]"}, "mergeable_state": "clean",
            "base": {"repo": repo, "ref": "main", "sha": "base"},
            "head": {"repo": repo, "ref": self.branch, "sha": "head"},
        }
        self.commit = {"sha": "head", "commit": {"tree": {"sha": "tree"}},
                       "parents": [{"sha": "base"}]}
        self.run = {"head_sha": "head", "head_branch": self.branch, "conclusion": "success"}
        self.checks = [{"name": "gate", "state": "SUCCESS"}]
        self.base = "base"
        self.history = []
        self.created = self.merged = 0
        for item in [patch.dict("os.environ", GH_REPO="example/tap", GITHUB_SHA="base"),
                     patch("release_pr.api", side_effect=self.api),
                     patch("release_pr.gh", side_effect=lambda *args: json.dumps(self.checks)),
                     patch("time.sleep")]:
            item.start()
            self.addCleanup(item.stop)
        watcher = patch("subprocess.run")
        self.watch = watcher.start()
        self.addCleanup(watcher.stop)

    def api(self, path, *args):
        if path == "pulls":
            if "GET" in args:
                return self.history
            self.created += 1
            self.assertIn("base=main", args)
            self.assertIn("head=" + self.branch, args)
            return self.pr
        if path == "pulls/7/merge":
            self.merged += 1
            self.assertIn("sha=head", args)
            self.assertIn("PUT", args)
            return {"merged": True, "sha": "merged"}
        return {
            "commits/" + self.branch: self.commit,
            "actions/workflows/ci.yml/dispatches": {"workflow_run_id": 42},
            "actions/runs/42": self.run,
            "pulls/7": self.pr,
            "branches/main": {"commit": {"sha": self.base}},
        }[path]

    def release(self):
        release_pr.release("1.2.3", "tree")

    def refused(self):
        with self.assertRaises(SystemExit):
            self.release()
        self.assertEqual(self.merged, 0)

    def test_create_and_retry(self):
        self.release()
        self.assertEqual((self.created, self.merged), (1, 1))
        self.history = [self.pr]
        self.release()
        self.assertEqual((self.created, self.merged), (1, 2))

    def test_snorq_has_its_own_branch(self):
        self.branch = self.pr["head"]["ref"] = self.run["head_branch"] = "codex/snorq-1.2.3"
        release_pr.release("1.2.3", "tree", "snorq")
        self.assertEqual((self.created, self.merged), (1, 1))

    def test_closed_draft_or_foreign(self):
        for changes in [{"state": "closed"}, {"draft": True}, {"user": {"login": "other"}},
                        {"base": dict(self.pr["base"], ref="other")},
                        {"head": dict(self.pr["head"], repo={"full_name": "other/tap"})}]:
            self.history = [dict(self.pr, **changes)]
            self.refused()
        self.assertEqual(self.created, 0)
        self.watch.assert_not_called()

    def test_extra_changes(self):
        self.commit["commit"]["tree"]["sha"] = "other"
        self.refused()
        self.assertEqual(self.created, 0)

    def test_wrong_ci_or_moved_branch(self):
        self.run["head_sha"] = "other"
        self.refused()
        self.run["head_sha"] = "head"
        self.base = "other"
        self.refused()
        self.base = "base"
        self.watch.side_effect = lambda *a, **k: self.pr["head"].update(sha="other")
        self.refused()

    def test_failed_ci(self):
        self.watch.side_effect = subprocess.CalledProcessError(1, "gh")
        with self.assertRaises(subprocess.CalledProcessError):
            self.release()
        self.assertEqual(self.merged, 0)

    def test_gate_and_other_checks(self):
        self.checks = []
        self.refused()
        self.checks = [{"name": "gate", "state": "SUCCESS"}]
        for state in ["PENDING", "FAILURE", "CANCELLED"]:
            self.checks.append({"name": "other", "state": state})
            self.refused()
            self.checks.pop()
        self.pr["mergeable_state"] = "blocked"
        self.refused()


if __name__ == "__main__":
    unittest.main()
