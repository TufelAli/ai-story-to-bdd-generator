# AI Story-to-BDD Generator & Traceability Matrix

Generates executable **Gherkin `.feature` scenarios** (positive, boundary, negative, and data-driven `Scenario Outline` tables) plus a **Requirement Traceability Matrix (RTM)** from structured financial user stories—offline deterministically or with optional LLM refinement (`--use-llm`).

> All user stories, operator IDs, and wire limits in `sample_data/` are synthetic.

## Quick Start

```bash
# Run tests
python -m unittest discover -s tests -v

# Generate .feature + traceability-matrix.md/.json
PYTHONPATH=src python -m story_to_bdd \
  --story sample_data/cash_wire_story.json \
  --out-dir artifacts
```
