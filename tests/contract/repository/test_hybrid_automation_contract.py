from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WORKFLOWS = ROOT / ".github" / "workflows"
AUTO_MERGE = WORKFLOWS / "approved-dependency-auto-merge.yml"
DEPENDENCY_GUIDE = ROOT / "docs" / "operations" / "dependency-refresh.md"
AGENTS = ROOT / "AGENTS.md"


def test_auto_merge_requires_current_owner_approval_and_patch_only_uv_update() -> None:
    content = AUTO_MERGE.read_text(encoding="utf-8")

    assert "pull_request_review:" in content
    assert "workflow_run:" in content
    assert "owner_reviews" in content
    assert '"CodeQL"' in content
    assert '"CodeQL (Python) (python)"' in content
    assert '"Socket Security: Pull Request Alerts"' in content
    assert '"Socket Security: Project Report"' in content
    assert '"test (3.11)"' in content
    assert '"build"' in content
    assert "github.event.review.state == 'approved'" in content
    assert "github.actor == github.repository_owner" in content
    assert 'review_event.get("commit_id") != event_pr["head"]["sha"]' in content
    assert 'pull_request["user"]["login"] != "dependabot[bot]"' in content
    assert 'startswith("dependabot/uv/")' in content
    assert r"(?:chore|build)\(deps-dev\): bump" in content
    assert "old_version[:2] != new_version[:2]" in content
    assert '{"pyproject.toml", "uv.lock"}' in content
    assert '"--auto", "--squash"' in content
    assert "pull_request_target:" not in content
    assert "security-related updates require manual review" in content
    assert "security_labels" in content
    assert "dependabot alert" in content
    assert "vulnerabilit(?:y|ies)" in content
    assert "dependabot/alerts?state=open" in content
    assert 'review_event.get("state") == "dismissed"' in content
    assert "--disable-auto" in content


def test_hybrid_automation_policy_matches_repository_contracts() -> None:
    guide = DEPENDENCY_GUIDE.read_text(encoding="utf-8")
    agents = AGENTS.read_text(encoding="utf-8")

    assert "owner approves the current PR head" in guide
    assert "owner explicitly approves" in agents
    assert "uv development dependency patch update" in agents
    assert "GitHub Actions updates (owned by Renovate)" in agents
