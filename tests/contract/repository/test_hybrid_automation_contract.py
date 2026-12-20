from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WORKFLOWS = ROOT / ".github" / "workflows"
AUTO_MERGE = WORKFLOWS / "approved-dependency-auto-merge.yml"
AI_REVIEW = WORKFLOWS / "ai-maintenance-review.yml"
DEPENDENCY_GUIDE = ROOT / "docs" / "operations" / "dependency-refresh.md"
AGENTS = ROOT / "AGENTS.md"


def test_auto_merge_requires_current_owner_approval_and_patch_only_uv_update() -> None:
    content = AUTO_MERGE.read_text(encoding="utf-8")

    assert "pull_request_review:" in content
    assert "github.event.review.state == 'approved'" in content
    assert "github.actor == github.repository_owner" in content
    assert 'review.get("commit_id") != pull_request["head"]["sha"]' in content
    assert 'pull_request["user"]["login"] != "dependabot[bot]"' in content
    assert 'startswith("dependabot/uv/")' in content
    assert r"chore\(deps-dev\): bump" in content
    assert "old_version[:2] != new_version[:2]" in content
    assert '{"pyproject.toml", "uv.lock"}' in content
    assert '"--auto", "--squash"' in content
    assert "pull_request_target:" not in content
    assert "security-related updates require manual review" in content


def test_ai_review_is_read_only_scoped_and_secret_gated() -> None:
    content = AI_REVIEW.read_text(encoding="utf-8")

    assert "anthropics/claude-code-action@bbf0250c9672175517039bce8e01e0ec1dfc7b23" in content
    assert "ANTHROPIC_API_KEY" in content
    assert "--allowedTools Read,Grep,Glob" in content
    assert "Do not edit or create files" in content
    assert "Do not propose changes to skills/" in content
    assert '      - "src/**"' in content
    assert '      - "docs/**"' in content
    assert "contents: read" in content
    assert "pull-requests: write" in content
    assert "pull_request_target:" not in content


def test_hybrid_automation_policy_matches_repository_contracts() -> None:
    guide = DEPENDENCY_GUIDE.read_text(encoding="utf-8")
    agents = AGENTS.read_text(encoding="utf-8")

    assert "owner approves the current PR head" in guide
    assert "read-only AI review suggestions" in guide
    assert "owner explicitly approves" in agents
    assert "uv development dependency patch update" in agents
    assert "GitHub Actions updates," in agents
