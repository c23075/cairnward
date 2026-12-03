# Cairnward overview

What Cairnward is, and where it sits among the other parts of an agentic system. For the design
in detail see [spec.md](spec.md); for what it doesn't do, [limitations.md](limitations.md); for how
far along it is, [status.md](status.md).

## What it is

A local privacy and security gateway for AI chat clients and coding agents, on one person's machine or
next to one agent workload. It enforces policy on every model call, tool call and connection, and
keeps a tamper-evident audit log. Everything an agent reaches goes through it: a model gateway, an MCP and tool
proxy, a policy engine with human approvals, redaction, an egress proxy (the only way out to the
network), a hash-chained audit log and an encrypted transcript vault. Agents run in an OS sandbox.
The model and its clients are treated as untrusted; enforcement sits outside them.

## Where it sits between agents, models and MCP servers

In MCP's terms, a host application runs clients that connect to servers offering tools. An agent
harness (Claude Code, Aider, opencode, a chat app) is the loop that calls a model, reads the tool
calls it asks for, and runs them. Cairnward sits on every connection that loop makes:

```text
 harness or chat app  ──model calls──▶  model gateway  ──▶  local or hosted models
 (in Cairnward's      ──tool calls───▶  MCP proxy      ──▶  MCP servers, plugins
  OS sandbox)         ──network──────▶  egress proxy   ──▶  allow-listed hosts
                                             │
                          policy · approvals · redaction · audit log
```

- **To the harness, Cairnward is the model provider and one MCP server.** It offers an
  OpenAI-compatible endpoint and a proxy that lists the tools of the servers behind it.
- **To models and MCP servers, it is an ordinary client.** They need no changes.
- **Plugins are MCP servers under Cairnward's contract**: no network of their own; models and
  outside requests only through Cairnward ([plugins](plugins.md)).
- **It is not a harness or an orchestrator.** It doesn't plan, choose tools or call them on its
  own. Those stay with the agent.

### Enforcement, not only monitoring

A monitoring tool sees a copy of the traffic and reports afterwards. Cairnward is different in
two ways:
1. **It is inline.** Each model call, tool call and connection is checked before it happens, and
   can be allowed, denied, held for your approval or redacted. The audit record is written before
   the effect, so the log can't miss what happened through Cairnward.
2. **It can't be routed around by a sandboxed agent.** The sandbox gives the agent no network of
   its own, so Cairnward is its only way out. Programs outside the sandbox can still reach the
   network and local model servers directly ([spec §3.2](spec.md)), so only traffic through
   Cairnward is covered.

On one person's machine, that makes Cairnward most of the governance stack: you write the policy,
it enforces it, and its log is the record. In a company it is the local enforcement point and a
source of evidence; deciding policy and watching many machines belong to the central layers below.

## Provenance and traceability

Cairnward keeps a dated, tamper-evident record of what an agent did through it. That record is the
base for provenance in research, OSINT and audits; turning it into a record of sources and findings
is a plugin's job ([ADR-0017](adr/0017-research-as-a-plugin.md)).

**What it records**, for traffic through Cairnward:
- Every model and tool call: what, when, through which client or run, and the model name the
  provider reported. Records hold SHA-256 digests of prompts and replies, not the text.
- The full conversation text, in the encrypted vault, so a result can be reproduced.
- Every outbound connection by host, per run (`cairnward audit egress`).
- Files a plugin saves through `/cairnward/artifacts`, as Git commits, each with an audit record.
- Proof that the record wasn't changed, and when it existed: the hash chain, signed checkpoints
  anchored hourly to a private repository, optional RFC 3161 timestamps, and proofs for single
  records ([spec §5.2](spec.md)).

**What it doesn't do:**
- **Record sources.** Egress sees the host, not the page or what came back. With TLS inspection on
  (off by default) it checks each request's method and path and audits the path as a digest, still
  not the content. A snapshot of each source has to be saved on purpose.
- **Link findings to sources.** Citations and quotes belong in a research plugin.
- **Disclose safely.** Digests of short prompts can be guessed, a saved file's record holds only its
  commit id, and there is no export of chosen records for a reviewer: deferred
  [ADR-0023](adr/0023-verifiable-provenance.md).
- **Cover other traffic,** such as pages read in a browser or a provider's own web app.
- **Prove which model ran,** only the name the provider's API reported.

**How it relates to the usual principles:**

| Principle | Part of Cairnward's job? |
|---|---|
| Traceability | Yes, the core: who did what, when and through which path, tamper-evident and dated |
| Explainability of its own decisions | Yes: each allow, deny or ask carries Cairnward's reason, and `cairnward policy explain` shows a decision without running it |
| Explainability of the model's decisions | No: the model is untrusted, so Cairnward checks what it does, not why |
| Interpretability | Only of its own policy, which stays in plain settings files with predictable risk tiers. The model's internals are out of scope |
| Teachability | Only as teaching the user: warnings, `doctor` and docs on what each setting weakens. Remembered approvals are the one way policy "learns", which is why high-risk actions are never remembered |

## Where it sits in an agentic system stack


An enterprise stack for agentic systems has several layers, usually supplied by different
products. Cairnward covers the **runtime** layers on one host, between the agent and everything
it reaches (models, tools, the network, the file system), and produces evidence for the layers
above. It has none of the central layers.

```mermaid
flowchart TB
    subgraph Central["Central layers: not Cairnward"]
        GRC["Governance, risk and compliance<br/>inventories, DPIAs, MRM"]
        IAM["Identity and access<br/>IdP, privileged access"]
        CP["Central policy and configuration"]
        SIEM["SIEM and monitoring"]
    end
    subgraph Host["One host: an agent workload or a person's machine"]
        AG["Agent or chat client"] --> CW
        subgraph CW["Cairnward"]
            GW["Model gateway"]
            MCP["MCP and tool proxy"]
            POL["Policy, approvals, redaction"]
            AUD["Audit log and vault"]
            EG["Egress proxy"]
        end
        SB["OS sandbox around the agent"]
        EDR["EDR on the host"]
    end
    CW --> LM["Local or hosted models"]
    CW --> TL["MCP servers, internal services"]
    EG --> NET(("Allow-listed hosts"))
    CP -.->|"config files"| CW
    AUD -.->|"audit export, OpenTelemetry"| SIEM
    IAM -.->|"host access only"| Host
```

| Layer | Usually supplied by | Cairnward's role |
|---|---|---|
| **Governance, risk and compliance** (AI inventories, DPIAs, model risk management, mapping to the AI Act or ISO/IEC 42001) | GRC platforms, the DPO's and MRM teams' processes | **None.** It produces evidence these processes can use ([what it contributes](compliance-governance.md#what-cairnward-contributes)) |
| **Identity and access** (agents as accounts, roles, privileged access) | Identity provider, privileged-access tooling, workload identity | **Weak.** API keys per client and short-lived keys per run; no users or roles. Approvals come from whoever owns the host |
| **Central policy and configuration** | Policy engines, configuration management | **Local only.** TOML files on the host; deliver them with configuration management and alert on drift |
| **Model gateway** (routing, provider control, budgets) | Commercial AI gateways, LLM proxies | **Yes, on the host.** OpenAI-compatible endpoint; hosted providers allowed, asked about or denied per environment; providers that may train on prompts confined to scratch environments; budgets |
| **Data loss prevention and redaction** | Enterprise DLP, CASB | **Partial.** Text redaction in model, MCP and plugin traffic (its own patterns, optionally Presidio). Attachments and images aren't scanned |
| **Tool and MCP governance** | MCP gateways, agent platforms | **Yes.** Tool definitions pinned by hash, allow / ask / deny per tool, changed tools held for review, untrusted content tracked before user-only actions |
| **Containing the agent on the host** | Containers and VMs, EDR | **Yes.** Agents run in an OS sandbox (srt or OpenShell): writes only to the workspace, the home folder hidden, network only through egress. EDR still watches the whole host |
| **Network egress control** | Secure web gateway, firewall, TLS-inspecting proxy | **Yes, per agent.** Network off by default, host allow-lists or a prompt per host, DNS checks against reaching this machine, optional TLS inspection with method and path rules |
| **Human oversight** | Workflow and approval tools | **Yes, on the host.** Approvals in Cairnward's own interface, never answered by the model |
| **Logging and monitoring** | SIEM, OpenTelemetry pipelines | **Produces the records, doesn't store them centrally.** Hash-chained, content-free audit log with anchors, JSON-lines export and OpenTelemetry spans |
| **Data lifecycle** (retention, erasure, encryption) | Records management, key management | **Yes, for its own data.** Conversations encrypted one by one, crypto-shredding on purge, retention per environment, encrypted backups |

**How to read it:** Cairnward is an enforcement point, not where policy is decided. It keeps
control outside the model, which is treated as untrusted. It fits best where central products are
weak: local or self-hosted models with regulated data, separating data classes or matters, and
agents on people's own machines. The central layers are what a company [must add](compliance-governance.md#what-the-company-must-add),
and the [planned control plane](plan/enterprise-poc.md) would supply some of them. Its first piece, a read-only fleet view of sessions across instances, is [Cairnsteward](https://github.com/c23075/cairnsteward), which is now planned as the full enterprise control plane: users, model risk management and evidence for GRC tools ([ADR-0021](adr/0021-managed-mode.md), proposed).
