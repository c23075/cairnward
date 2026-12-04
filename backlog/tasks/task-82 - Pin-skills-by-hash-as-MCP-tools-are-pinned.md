---
id: TASK-82
title: Pin skills by hash, as MCP tools are pinned
status: To Do
assignee:
  - '@agent'
created_date: '2026-12-04T01:46:12Z'
updated_date: '2026-12-04T01:46:44Z'
labels:
  - security
dependencies: []
priority: medium
type: work
ordinal: 82000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Skills are served as MCP prompts and resources (src/cairnward/skills.py, mcp/hub.py) with no review step: a changed SKILL.md or skill file is served at once. Tool definitions are pinned by hash and held for review when they change (mcp_pinning). Skill text enters the model's context as instructions, so it is at least as much an injection risk as a tool description. Pin each skill's files by hash when mcp_pinning is on, hold a changed skill until it is approved again (an approve command and a dashboard note), audit the approval, and run the same instruction-like-text warnings as for tool descriptions. Add the gap to docs/limitations.md until it is done, and update spec §4.2 and docs/clients/mcp.md with the code. Related: TASK-72 scans skills before they are registered; this task gives skills the pinning that TASK-72 relies on as the control.
<!-- SECTION:DESCRIPTION:END -->
