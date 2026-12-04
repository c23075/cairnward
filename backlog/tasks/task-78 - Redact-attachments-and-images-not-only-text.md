---
id: TASK-78
title: Redact attachments and images, not only text
status: To Do
assignee:
  - '@agent'
created_date: '2026-12-03T14:09:46Z'
labels:
  - security
  - models
dependencies: []
priority: medium
type: work
ordinal: 78000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Redaction scans text in model, MCP and plugin traffic, but not attachments or images ([overview](/docs/overview.md)), so a screenshot or PDF can carry a secret or personal data to a hosted model unchecked. Extract text from common attachments (PDF, office files) and run OCR on images where a local engine is installed, then scan it as text. Where it can't be scanned, say so in the decision and audit it, as with unavailable detectors today.
<!-- SECTION:DESCRIPTION:END -->
