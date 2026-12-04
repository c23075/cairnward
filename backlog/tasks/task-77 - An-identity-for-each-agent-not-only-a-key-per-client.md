---
id: TASK-77
title: An identity for each agent, not only a key per client
status: To Do
assignee:
  - '@agent'
created_date: '2026-12-03T14:09:45Z'
labels:
  - security
  - clients
dependencies: []
priority: low
type: work
ordinal: 77000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Identity and access is Cairnward's weakest layer ([overview](/docs/overview.md)): API keys per client and short-lived keys per run, no users or roles. Give each agent and sub-agent its own identity in policy and the audit log, so rules and records can name it, and keys can be tied to it. Workload identity standards (SPIFFE-style) are one option to look at; a design note or ADR first.
<!-- SECTION:DESCRIPTION:END -->
