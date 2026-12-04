---
id: TASK-79
title: Alert on unusual activity found in the audit log
status: To Do
assignee:
  - '@agent'
created_date: '2026-12-03T14:09:46Z'
labels:
  - audit
  - dashboard
dependencies: []
priority: low
type: work
ordinal: 79000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The audit log records everything but raises nothing. Add alerts in the dashboard (and the audit, and optionally OpenTelemetry) for patterns worth a look: a run's first connection to a new host, a burst of refusals (with TASK-73), a tool whose definition changed, unusual volume to one host, approvals answered from memory far more than asked. Each rule switchable; alerts are advice and never block on their own.
<!-- SECTION:DESCRIPTION:END -->
