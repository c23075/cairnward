# Cairnward overview

What Cairnward is, and where it sits among the other parts of an agentic system. For the design
in detail see [spec.md](spec.md); for what it doesn't do, [limitations.md](limitations.md); for how
far along it is, [status.md](status.md).

## What it is

A local privacy gateway for AI chat clients and coding agents on one person's machine, or next to
one agent workload. Everything an agent reaches goes through it: a model gateway, an MCP and tool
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

## How it differs from similar projects

Two open-source projects that come up in comparisons work at other layers, so they're closer to
things that could run behind Cairnward than to alternatives. What's said about them here comes
from their own READMEs and listings (checked 2026-12-03), not from reading their code or any
independent audit. Neither has been tried with Cairnward.

| | **Cairnward** | **[IronClaw](https://github.com/nearai/ironclaw)** (NEAR AI) | **[SurfSense](https://github.com/MODSetter/SurfSense)** |
|---|---|---|---|
| **What it is** | A gateway that enforces rules on what an agent does | A personal AI assistant in Rust, a security-focused version of OpenClaw | A self-hosted research and knowledge app, presented as an open alternative to NotebookLM and Perplexity |
| **Is it an agent?** | No. Planning and choosing tools stay with the harness | Yes. It runs the model-and-tools loop itself | It includes agents (scheduled research, briefs, alerts), but it's an application, not an enforcement layer |
| **Containment** | Any agent runs in an OS sandbox with no network of its own; Cairnward is its only way out | Its own untrusted tools run in WebAssembly sandboxes with permissions per capability; API keys are kept from the model | A web app; access control is roles on search spaces (Owner, Admin, Editor, Viewer) |
| **Main job** | Model gateway, MCP proxy, policy and approvals, redaction, egress proxy, audit log, transcript vault | Being a secure assistant you talk to | Gathering 25+ sources (Drive, Slack, Notion, GitHub, Jira, search engines) and answering with citations |
| **Trust in the model** | Untrusted; enforcement sits outside the model and its clients | IronClaw's own runtime enforces its sandbox | Trusts itself and the model you configure |
| **Hosting** | One person's machine or one agent workload; local or hosted models, per environment | Locally, or on NEAR AI Cloud in trusted execution environments; NEAR AI models by default, others supported | Self-hosted server, models through LiteLLM |

- **IronClaw** puts security inside one agent. Cairnward puts it outside, so it applies to
  whichever agent you use, including one whose code or model you don't trust. IronClaw could in
  principle run behind Cairnward, but it isn't a documented client.
- **SurfSense** does the research and knowledge-base work that Cairnward leaves out; here that is
  a separate project ([ADR-0017](adr/0017-research-as-a-plugin.md)). It accepts
  OpenAI-compatible models, so it could use Cairnward's model gateway and get redaction, provider
  rules and audit records for its model calls. Its connectors make their own network requests,
  which Cairnward sees only if SurfSense runs in the sandbox with egress through Cairnward.
