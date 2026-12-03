---
id: TASK-76
title: Let users choose how much an approval request shows
status: To Do
assignee:
  - '@agent'
created_date: '2026-12-03T14:06:18Z'
labels:
  - security
  - clients
dependencies: []
priority: low
type: work
ordinal: 76000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
An `approval_detail` privacy setting, per environment: `brief` (action, target, reason), `standard` (adds the arguments preview, cut at 2,000 characters, as since TASK-75) and `full` (the whole arguments, and the list of untrusted content read before the request). `standard` stays the default. `brief` hides what a tool call would send (I43, T-42), so it is a weakening: shown as a privacy warning and in settings snapshots, and audited (D55). Whether to ask at all is already the `approvals` setting (off, high_only, tiered); this only changes how much a request shows.
<!-- SECTION:DESCRIPTION:END -->
