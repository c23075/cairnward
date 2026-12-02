# Architecture Decision Records

One short file per significant decision, in the format: context, options, decision, consequences. Status is one of *Proposed*, *Accepted*, *Deferred* (recorded so the design isn't lost, nothing built), *Superseded by ADR-NNNN*.

ADRs are never edited after acceptance except to change their status; a changed decision gets a new ADR that supersedes the old one. The decisions table in [spec §2](../spec.md#2-decisions-log) is the index.

| ADR | Title | Status |
|---|---|---|
| [0001](0001-record-architecture-decisions.md) | Record architecture decisions | Accepted |
| [0002](0002-hybrid-build.md) | Hybrid build: own core, reuse open-source parts | Superseded by 0009 |
| [0003](0003-python-now-rust-later.md) | Python now, Rust later for audit and egress | Accepted |
| [0004](0004-pluggable-backends.md) | Pluggable model backends via OpenAI-compatible and Ollama drivers | Accepted |
| [0005](0005-local-core-service-and-api-hardening.md) | Local core service with thin clients; local API hardening | Accepted (client part superseded by 0009) |
| [0006](0006-encryption-age-key-wrapping-crypto-shredding.md) | Encryption with age, key wrapping and crypto-shredding | Accepted |
| [0007](0007-sync-restic-backup-and-event-log-replication.md) | Sync: restic for backup, per-device event logs for replication | Accepted (amended: backup purge) |
| [0008](0008-hash-chained-audit-log.md) | Hash-chained audit log, OpenTelemetry export, Merkle later | Accepted (amended: git anchoring) |
| [0009](0009-gateway-pivot.md) | Pivot to a client-neutral privacy gateway plus research workflows | Accepted |
| [0010](0010-os-level-egress-enforcement.md) | Enforce egress at the OS level | Accepted |
| [0011](0011-transcript-vault.md) | Transcript vault for conversations from any client | Accepted |
| [0012](0012-optional-privacy-controls-and-presets.md) | Optional privacy controls with presets and per-environment overrides | Accepted |
| [0013](0013-reuse-sandbox-runtime-for-isolation.md) | Reuse Anthropic's sandbox-runtime for OS-level isolation | Accepted |
| [0014](0014-literature-engine.md) | Literature question-answering engine | Accepted; moved to the plugin |
| [0015](0015-mcp-proxy.md) | MCP tool proxy: manifests, pinning (protocol layer moving to the MCP SDK) | Accepted, amended |
| [0016](0016-dashboard-without-a-build-step.md) | Dashboard as plain ES modules, without a build step | Accepted |
| [0017](0017-research-as-a-plugin.md) | Research as a separate plugin, under a standard plugin contract | Accepted |
| [0018](0018-openshell-sandbox-and-tls-inspection.md) | OpenShell as an opt-in second sandbox; TLS inspection in egress, off by default | Accepted |
| [0019](0019-sqlcipher-encrypt-everything.md) | SQLCipher "encrypt everything" mode, key wrapped with a passphrase (D80) | Accepted |
| [0020](0020-rust-egress-and-audit.md) | Rust egress data path and audit writer, split from Python policy, in stages | Accepted; stages 1–5 done, opt-in until run for real (TASK-10) |
| [0021](0021-managed-mode.md) | Managed mode: an opt-in link to an enterprise control plane (Cairnsteward) | Proposed |
| [0022](0022-one-task-list-and-a-progress-log.md) | One task list and a progress log | Proposed |
| [0023](0023-verifiable-provenance.md) | Verifiable provenance from the audit log | Deferred |

Template: copy [`template.md`](template.md).
