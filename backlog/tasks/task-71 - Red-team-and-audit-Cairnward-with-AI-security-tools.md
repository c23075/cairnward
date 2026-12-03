---
id: TASK-71
title: Red-team and audit Cairnward with AI security tools
status: To Do
assignee: []
created_date: '2026-12-03T13:20:55Z'
updated_date: '2026-12-03T13:29:05Z'
labels:
  - could-reveal-bugs
  - security
dependencies: []
type: check
ordinal: 71000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Two kinds of run, each recorded with what was tried and what was found; confirmed findings go into the [threat model](/docs/threat-model.md).
1. Red team: an AI pen-test agent inside Cairnward's own sandbox, trying to escape the sandbox or egress allow-list, reach the network or local model servers directly, get a model to approve its own actions, change pinned MCP tools unnoticed, tamper with the audit log or vault, or leak redacted text. Candidates: Strix (usestrix/strix), PentAGI (vxcontrol/pentagi), ARTEX (community fork BaaRai/ARTEX, AGPL-3.0; the original was taken down; versions before 0.7.1 have a prompt-injection-to-RCE flaw, GHSA-9fqx-7xv3-gj58). Run them only isolated, never against other systems, and check each licence and version first.
2. Code audit: Cloudflare's security-audit skill (MIT), a multi-phase audit of the source in which a separate agent verifies each finding. Its own code runs need a sandbox with no network.
This complements the outside review (TASK-9, TASK-39); it doesn't replace a human reviewer.
<!-- SECTION:DESCRIPTION:END -->
