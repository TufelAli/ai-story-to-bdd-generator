from __future__ import annotations

import argparse
import json
from pathlib import Path

from story_to_bdd.generator import generate_bdd_artifacts, load_story


def run_cli(story_path: str | Path, out_dir: str | Path = "artifacts", use_llm: bool = False) -> dict:
    story = load_story(story_path)
    artifacts = generate_bdd_artifacts(story, use_llm=use_llm)

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    slug = str(story.get("story_id", "story")).lower().replace(" ", "-")
    (out / f"{slug}.feature").write_text(artifacts["feature_text"], encoding="utf-8")
    (out / "traceability-matrix.md").write_text(artifacts["rtm_markdown"], encoding="utf-8")
    (out / "traceability-matrix.json").write_text(
        json.dumps(artifacts["rtm_json"], indent=2), encoding="utf-8"
    )
    return artifacts


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Gherkin BDD scenarios and RTM from a user story")
    parser.add_argument("--story", required=True, help="Path to user story JSON")
    parser.add_argument("--out-dir", default="artifacts", help="Output directory")
    parser.add_argument("--use-llm", action="store_true", help="Enable optional LLM generation")
    args = parser.parse_args()

    result = run_cli(args.story, args.out_dir, use_llm=args.use_llm)
    rtm = result["rtm_json"]
    print(f"Generated BDD feature + RTM ({rtm['covered_count']}/{rtm['total_requirements']} requirements) -> {args.out_dir}")


if __name__ == "__main__":
    main()
