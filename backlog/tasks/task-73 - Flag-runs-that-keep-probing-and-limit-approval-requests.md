---
id: TASK-73
title: Flag runs that keep probing, and limit approval requests
status: To Do
assignee:
  - '@agent'
created_date: '2026-12-03T13:35:31Z'
labels:
  - security
  - sandbox
dependencies: []
priority: medium
type: work
ordinal: 73000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the 2026-12-03 [threat model review](/docs/reviews/threat-model-2026-12-03.md). T-41: alert, in the dashboard and audit, when a run's requests keep being refused (egress, environments, this machine's addresses). T-42: a per-run limit on pending approval requests, so an agent can't wear the owner down. Both switchable (D55).
<!-- SECTION:DESCRIPTION:END -->
