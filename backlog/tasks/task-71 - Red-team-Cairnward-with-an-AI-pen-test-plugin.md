---
id: TASK-71
title: Red-team Cairnward with an AI pen-test plugin
status: To Do
assignee: []
created_date: '2026-12-03T13:20:55Z'
labels:
  - could-reveal-bugs
  - security
dependencies: []
type: check
ordinal: 71000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Run an AI penetration-testing agent or plugin against Cairnward, as an adversarial agent inside its own sandbox: try to escape the sandbox or egress allow-list, reach the network or local model servers directly, get a model to approve its own actions, change pinned MCP tools unnoticed, tamper with the audit log or vault, or leak redacted text. Record each attempt and its result, and add confirmed findings to the [threat model](/docs/threat-model.md). This complements the outside review (TASK-9, TASK-39); it doesn't replace a human reviewer.
<!-- SECTION:DESCRIPTION:END -->
