---
id: TASK-81
title: Design support for multi-agent workflows
status: To Do
assignee:
  - '@agent'
created_date: '2026-12-03T14:28:55Z'
labels:
  - security
  - audit
dependencies: []
priority: medium
type: work
ordinal: 81000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Cairnward stays a gateway, not a coordinator, but it sees each run on its own. For agents that start other agents it needs ([threats T-45 to T-47](/docs/threat-model.md)): the chain of who started whom, shown in approvals and the audit log; delegation that never gives a sub-agent more than its parent (no confused deputy); a workflow ID linking every run, for tracing and proofs; limits and approval budgets per workflow, so splitting work across agents doesn't get round them, and approvals grouped by workflow; untrusted content followed from one agent to the next; and separate workspaces per agent, or explicit, audited sharing. Design first (an ADR), then tasks. Builds on TASK-77 (agent identity), TASK-73 (limits) and TASK-79 (alerts). Scale is a separate limit: the maths plan already runs large parallel work standalone.
<!-- SECTION:DESCRIPTION:END -->
