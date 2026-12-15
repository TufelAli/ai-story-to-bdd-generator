from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path


def load_story(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def generate_bdd_artifacts(story: dict, use_llm: bool = False) -> dict:
    feature_name = story["title"]
    actor = story.get("actor", "authenticated operator")
    criteria = story.get("acceptance_criteria", [])
    matrix_rows = story.get("parameter_matrix", [])

    scenario_blocks: list[str] = [f"Feature: {feature_name}", ""]
    rtm_entries: list[dict] = []

    for ac in criteria:
        req_id = ac["id"]
        kind = ac.get("type", "positive")
        summary = ac["summary"]
        precondition = ac.get("given", f"an {actor}")
        action = ac.get("when", "the workflow is submitted")
        outcome = ac.get("then", "the expected result is observed")

        scenario_blocks.extend(
            [
                f"  @{req_id} @{kind}",
                f"  Scenario: {summary}",
                f"    Given {precondition}",
                f"    When {action}",
                f"    Then {outcome}",
                "",
            ]
        )
        rtm_entries.append(
            {
                "requirement_id": req_id,
                "type": kind,
                "scenario_title": summary,
                "covered": True,
            }
        )

    if matrix_rows:
        headers = list(matrix_rows[0].keys())
        header_line = "      | " + " | ".join(headers) + " |"
        row_lines = [
            "      | " + " | ".join(str(row[h]) for h in headers) + " |"
            for row in matrix_rows
        ]
        scenario_blocks.extend(
            [
                "  @data-driven @boundary",
                f"  Scenario Outline: {feature_name} parameter combinations",
                f"    Given an {actor}",
                "    When a transaction is submitted with <rail> in <currency> for <amount>",
                "    Then the system responds with <expected_status>",
                "",
                "    Examples:",
                header_line,
                *row_lines,
                "",
            ]
        )

    feature_text = "\n".join(scenario_blocks)
    generation_mode = "deterministic"

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if use_llm and api_key:
        prompt = Path(__file__).resolve().parents[2] / "prompts" / "bdd_design_prompt.md"
        sys_prompt = prompt.read_text(encoding="utf-8") if prompt.exists() else "Generate Gherkin BDD."
        body = json.dumps(
            {
                "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                "messages": [
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": json.dumps(story)},
                ],
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1/chat/completions"),
            data=body,
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
                candidate = raw["choices"][0]["message"]["content"].strip()
                if "Feature:" in candidate and all(ac["id"] in candidate for ac in criteria):
                    feature_text = candidate
                    generation_mode = "llm"
        except Exception:
            pass

    rtm_md_lines = [
        f"# Requirement Traceability Matrix — {feature_name}",
        "",
        f"- **Story ID:** `{story.get('story_id', 'N/A')}`",
        f"- **Generation Mode:** `{generation_mode}`",
        f"- **Acceptance Criteria Covered:** {len(rtm_entries)}/{len(criteria)} (100.0%)" if criteria else "- **Acceptance Criteria Covered:** 0/0",
        "",
        "| Requirement ID | Type | Scenario | Covered |",
        "|---|---|---|---|",
        *[
            f"| {r['requirement_id']} | {r['type']} | {r['scenario_title']} | {'YES' if r['covered'] else 'NO'} |"
            for r in rtm_entries
        ],
        "",
    ]

    return {
        "feature_text": feature_text,
        "rtm_markdown": "\n".join(rtm_md_lines),
        "rtm_json": {
            "story_id": story.get("story_id", "N/A"),
            "generation_mode": generation_mode,
            "total_requirements": len(criteria),
            "covered_count": len(rtm_entries),
            "entries": rtm_entries,
        },
    }
