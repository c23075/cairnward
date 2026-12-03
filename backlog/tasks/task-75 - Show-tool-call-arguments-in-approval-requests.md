---
id: TASK-75
title: Show tool-call arguments in approval requests
status: Done
assignee:
  - '@agent'
created_date: '2026-12-03T13:41:37Z'
updated_date: '2026-12-03T13:55:40Z'
labels:
  - security
  - clients
dependencies: []
priority: high
type: work
ordinal: 75000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
An approval for a tool call shows the server and tool (`github/create_issue`) and Cairnward's reason, but not the arguments ([mcp/hub.py](/src/cairnward/mcp/hub.py), the `tool.call` action), so the owner approves without seeing what will be sent (threat T-42). Show the arguments in the inbox, `cairnward approvals` and the dashboard: shortened, with secrets masked by the same redaction scan that runs after approval. Also show how many requests like it this run has made. Remembered approvals ('this conversation', 'this environment') should say they cover any arguments. The audit record keeps digests of the arguments, not the text.
<!-- SECTION:DESCRIPTION:END -->
