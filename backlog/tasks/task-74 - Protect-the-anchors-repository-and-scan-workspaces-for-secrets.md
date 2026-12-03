---
id: TASK-74
title: Protect the anchors repository and scan workspaces for secrets
status: To Do
assignee:
  - '@owner'
created_date: '2026-12-03T13:35:31Z'
labels:
  - audit
  - security
dependencies: []
priority: medium
type: action
ordinal: 74000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the 2026-12-03 [threat model review](/docs/reviews/threat-model-2026-12-03.md), T-43. Refuse force-pushes and deletions on the anchors repository (a ruleset), so a stolen deploy key can't remove anchors. Run a secret scanner, such as gitleaks, on workspaces an agent wrote to before pushing them.
<!-- SECTION:DESCRIPTION:END -->
