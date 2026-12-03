import json
from pathlib import Path

from soulmap.runtime.io.markdown import parse_yaml_front_matter

REPO_ROOT = Path(__file__).resolve().parents[3]
DATASET_PATH = REPO_ROOT / "evals" / "datasets" / "agent_skills_trigger_cases.json"


def test_agent_skills_trigger_dataset_is_balanced_and_matches_manifest() -> None:
    """Keep positive and near-miss queries tied to the shipped description."""
    dataset = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    cases = dataset["cases"]
    manifest = parse_yaml_front_matter(
        (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8").splitlines()
    )
    assert manifest is not None

    assert dataset["skill_name"] == manifest["name"] == "soulmap-ai"
    assert dataset["skill_description"] == manifest["description"]
    assert dataset["evaluation_mode"] == "manual-agent-invocation"
    assert dataset["runs_per_query"] == 3
    assert len(cases) == 20
    assert sum(case["should_trigger"] is True for case in cases) == 10
    assert sum(case["should_trigger"] is False for case in cases) == 10
    assert len({case["id"] for case in cases}) == len(cases)
    assert len({case["query"].casefold() for case in cases}) == len(cases)
    assert all(case["query"].strip() and case["rationale"].strip() for case in cases)
