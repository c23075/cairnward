---
id: TASK-72
title: Scan plugins and skills before registering them
status: To Do
assignee:
  - '@agent'
created_date: '2026-12-03T13:29:05Z'
labels:
  - plugins
  - security
dependencies: []
priority: medium
type: work
ordinal: 72000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Authorisation decides whether a plugin, skill or MCP server may run; a scan should also inform that decision. Run security scanners at `cairnward plugin add` and `cairnward mcp approve` (and on each change of a pinned tool), and show the findings in the approval. Candidates: NVIDIA SkillSpector (Apache-2.0; static regex, AST and YARA rules, optional LLM judging; skills, Claude Code, Codex and MCP); mcp-scan (Invariant Labs, now Snyk: tool poisoning, shadowing, tools that change between listings); Cisco mcp-scanner. Scanners miss different things and can be evaded (a December 2026 survey found most threats flagged by only one of four scanners, and a SkillSpector bypass), so run more than one and treat results as advice, not a gate: sandboxing and tool pinning stay the controls. Any LLM judging must go through Cairnward's gateway, or be off (SkillSpector --no-llm), so a scanned skill's contents don't leave unaudited.
<!-- SECTION:DESCRIPTION:END -->
