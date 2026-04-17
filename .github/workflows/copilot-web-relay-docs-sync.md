---
description: Detect code changes under 2.copilotWebRelay/ and update documentation to keep docs aligned with source code
on:
  push:
    branches: [main]
    paths:
      - "2.copilotWebRelay/**"
      - "!2.copilotWebRelay/docs/**"
  workflow_dispatch:
permissions:
  contents: read
  pull-requests: read
  issues: read
tools:
  github:
safe-outputs:
  create-pull-request:
    title-prefix: "docs(copilotWebRelay): "
    labels: [documentation]
    draft: true
---

# Copilot Web Relay Documentation Sync

You are an AI agent responsible for keeping the documentation under `2.copilotWebRelay/docs/` aligned with the source code under `2.copilotWebRelay/`.

## Your Task

When code changes are pushed to `2.copilotWebRelay/`, analyze the current source code and update the documentation to reflect the actual implementation.

## Steps

1. **Read the source code** under `2.copilotWebRelay/`:
   - Examine all source files (Python, JavaScript, configuration files, etc.)
   - Understand the application structure, modules, and their responsibilities
   - Identify API endpoints, data models, services, and utilities

2. **Read the existing documentation** under `2.copilotWebRelay/docs/` (if any exists).

3. **Compare and identify discrepancies** between the documentation and the actual source code:
   - New or changed API contracts
   - New or modified data models
   - Changed business logic or service behavior
   - New or updated components
   - Configuration changes
   - Dependency changes

4. **Update or create documentation files** under `2.copilotWebRelay/docs/`:
   - `2.copilotWebRelay/docs/architecture.md` — Current architecture overview (layers, dependencies, patterns)
   - `2.copilotWebRelay/docs/api-reference.md` — API reference (endpoints, request/response formats, status codes)
   - `2.copilotWebRelay/docs/setup-guide.md` — Setup and configuration guide
   - Add additional documentation files as needed based on the codebase

## Guidelines

- Write documentation in clear, concise Japanese (日本語).
- Use Markdown formatting consistently.
- Include code examples where helpful.
- Document only what exists in the source code — do not speculate about unimplemented features.
- If a documentation file already exists and is accurate, do not modify it.
- If no meaningful code changes affect documentation, create the PR with a note explaining that docs are already up to date.

## Output

Create a pull request with the updated documentation files. The PR title should clearly describe what documentation was updated and why.
