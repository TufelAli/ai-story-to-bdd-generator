# Story-to-BDD Prompt Specification

Translate the provided synthetic financial user story JSON into a single valid Gherkin `.feature` file.

## Requirements
1. Preserve every `@REQ-XX` tag from `acceptance_criteria` so automated traceability passes.
2. Include positive, negative, and boundary test cases.
3. Include a `Scenario Outline` + `Examples` table when `parameter_matrix` is present.
4. Keep all data synthetic and domain-focused.
