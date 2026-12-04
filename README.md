# Cairnward

**A local privacy and security gateway for AI agents and chat apps, for one person on one machine.
It enforces your policy on every model call, tool call and connection, and keeps a
tamper-evident audit log.**

Local AI tools run on your computer, but they rarely show what they did or enforce what can
leave it. Cairnward sits between your chat apps, coding agents and models. It checks every
model call, tool call and outbound connection against a policy you control, records them in a
tamper-evident log, and runs tools in a sandbox whose only network route goes through Cairnward.

> **Status: early (v0.1.0, the first release), not ready to rely on.** It has been tested on one
> Linux machine and hasn't had an independent security audit. See [Status](#status).

## What it does

- **One local endpoint.** An OpenAI-compatible gateway for models and an MCP proxy for tools,
  with a separate API key per client.
- **Isolation enforced by the OS.** Agents, MCP servers and Cairnward's own core run in a
  sandbox with no network of their own. Their only way out is the egress proxy, which applies
  your allow-list. An opt-in Rust version of the proxy is being tried ([ADR-0020](docs/adr/0020-rust-egress-and-audit.md)).
- **Tamper-evident audit log.** A hash-chained record of every effect, written before it
  happens. It stores digests of prompts, not the text. `cairnward audit verify` checks the chain,
  signed checkpoints can carry Merkle proofs for single records, and an independent verifier
  (`cairnward-audit-rs`) re-checks an export without Python.
- **Your own copy of conversations.** A searchable vault, whichever client you used, encrypted
  per conversation. Lock with a passphrase, or purge by destroying the key. Optionally, the
  whole vault and audit databases are encrypted too (`cairnward store encrypt`, Linux x86-64).
- **Approvals outside the model.** Risky actions wait for your answer, and a model can't approve
  its own. Changed MCP tools are detected and disabled.
- **Reviewable agent runs.** `cairnward run` snapshots the project before and after, so you can
  diff or undo what an agent did, and set limits on requests, tokens and time.
- **Plugins under a contract.** A plugin runs sandboxed with no network of its own, and asks
  Cairnward for models and outside requests. See [Plugins](docs/plugins.md). A literature review plugin
  is a separate project, [`literature-review-agent-plugin`](https://github.com/c23075/literature-review-agent-plugin).
- **Built for CPU-only machines.** Scheduling, context limits and waiting-time estimates come
  from benchmarks on a desktop with no GPU.

Every protection can be switched off, and weakening one is visible and audited.

## How it fits together

```mermaid
flowchart LR
    C["Chat apps<br/>Open WebUI, Jan, LibreChat"] --> G
    A["Coding agents, sandboxed<br/>Aider, Qwen Code, opencode"] --> G
    subgraph Cairnward
        G["Gateway and MCP proxy"] --> P["Policy and approvals"]
        P --> L["Audit log and vault"]
        P --> E["Egress proxy"]
    end
    P --> M["Local models<br/>Ollama, llama.cpp"]
    E -->|"allow-listed hosts only"| I(("Internet"))
```

In a larger agentic system stack, Cairnward is the runtime enforcement and evidence layer on one
host; identity, central policy, central audit and GRC come from elsewhere. See
[where it sits in the stack](docs/overview.md#where-it-sits-in-an-agentic-system-stack).

## Privacy presets

`cairnward setup` asks you to choose one. Any setting can be overridden globally or per
environment.

| Setting | Open | Balanced | Strict |
|---|---|---|---|
| OS isolation | off | on | on |
| Network access | open | ask | allow-list |
| Hosted model backends | allow | ask | deny |
| Approvals | off | high risk only | by risk tier |
| Redaction of outbound text | off | warn | enforce |
| Conversation vault | off | full | full |
| Audit log | on | on | on |
| External audit checkpoints | off | off | git |
| Per-conversation keys (crypto-shredding) | off | on | on |
| MCP tool pinning | off | on | on |

## Quick start

You need Linux (developed on Debian and Ubuntu; on Windows, [use WSL2](docs/wsl2.md)), Python 3.12+, [uv](https://docs.astral.sh/uv/)
and [Ollama](https://ollama.com/). The sandbox also needs Node.js 22.12+, bubblewrap, socat and
ripgrep:

```bash
sudo apt install git bubblewrap socat ripgrep
```

Install Cairnward from the repository:

```bash
git clone https://github.com/c23075/cairnward.git ~/cairnward
```

```bash
cd ~/cairnward && uv sync
```

Pull the default models. The main model needs about 18 GB of memory at the default context, and
the [full setup guide](docs/getting-started.md) explains how to choose others.

```bash
ollama pull qwen3:30b && ollama pull qwen3:1.7b && ollama pull qwen3-embedding:0.6b
```

Choose a preset, install the sandbox and check that the protections work:

```bash
uv run cairnward setup --install-sandbox
```

Start it and leave it running. The gateway is at `http://127.0.0.1:8484/v1`:

```bash
uv run cairnward serve
```

Then, in another terminal, create an API key for a client and open the dashboard:

```bash
uv run cairnward client add my-chat-app
```

The key can use only the default environment; add `--environment <name>` (repeatable) to choose
others.

```bash
uv run cairnward dashboard
```

## Using it

Run a coding agent in the sandbox from your project folder, then review what it changed:

```bash
uv run --project ~/cairnward cairnward run --profile aider --env coding -- aider
```

```bash
uv run cairnward runs diff <run-id>
```

See what happened, and check that the log is intact:

```bash
uv run cairnward audit log --last 30
```

```bash
uv run cairnward audit verify
```

Client setup guides: [Open WebUI](docs/clients/open-webui.md), [Jan](docs/clients/jan.md),
[LibreChat](docs/clients/librechat.md), [Aider](docs/clients/aider.md),
[Qwen Code](docs/clients/qwen-code.md), [opencode](docs/clients/opencode.md),
[Goose](docs/clients/goose.md), [MCP](docs/clients/mcp.md).

## Status

Measured for real on the [reference machine](docs/bench/) (AMD Ryzen 3 3200G, 29 GB RAM, no GPU),
through the isolated server:

| Check | Result |
|---|---|
| Fixing a failing test with Aider | Passed 3 of 3, in about 3 to 7 minutes |
| Gateway overhead | 7 ms with protections off (meets target); 105 ms under Strict with isolation (target 150 ms; raised from 50 ms on purpose) |
| Core memory and start | 122 MB (meets target); starts in about 2.8 s with isolation on empty data (target 3 s) |
| First token, model loaded | 11 to 14 s fast model, 22 s main model (meets targets) |

**Not yet tried against the real thing,** only against stand-ins: remote backups, hosted providers, a real remote MCP server or OAuth provider, and the
chat apps' manual checklist.

**Known gaps:** the release workflow has never run, and no
one but the assistant that wrote the code has reviewed its security. It's meant for Linux. On
Windows it runs [inside WSL2](docs/wsl2.md), which hasn't been tried on a real machine yet; CI
also runs the unit tests on Windows.

Pending work is in one [task list](backlog/) (Backlog.md), shown in [status](docs/status.md); what
each session did is in the [progress log](docs/plan/progress.md), and each requirement's status in
[requirements-status.md](docs/plan/requirements-status.md).

**What this doesn't protect against:** it controls traffic and tools that pass through it. It
can't see what a chat app does outside its own sandbox if you run the app unconfined, and
locking doesn't erase earlier plaintext from disks or old backups. Read the
[threat model](docs/threat-model.md) before relying on it.

## Checking a download
Each release has a `SHA256SUMS` file, and every file is signed with
[Sigstore](https://www.sigstore.dev) by this repository's release workflow. Download the files you
want, `SHA256SUMS` and `SHA256SUMS.sigstore.json` into one folder, then:

```bash
# the checksum file was signed by this repository's release workflow for this tag
uvx sigstore@4.5.1 verify identity \
  --cert-identity "https://github.com/c23075/cairnward/.github/workflows/release.yml@refs/tags/v0.1.0" \
  --cert-oidc-issuer https://token.actions.githubusercontent.com \
  --bundle SHA256SUMS.sigstore.json SHA256SUMS
# and your downloads match it
sha256sum --check --ignore-missing SHA256SUMS
```

Use the tag you downloaded in place of `v0.1.0`. A matching checksum alone only shows the download
isn't damaged; the signature shows it's the original. With the GitHub CLI, `gh attestation verify
<file> --repo c23075/cairnward` checks GitHub's build provenance too.

## Documentation

All the docs, grouped by reader: [docs/README.md](docs/README.md). The main ones:
- [Overview](docs/overview.md): what Cairnward is and where it sits in an agentic system stack
- [Project status](docs/status.md): where things stand, open issues and what's left to test
- [Getting started](docs/getting-started.md): the full setup guide
- [Specification](docs/spec.md): the design and its decisions
- [Threat model](docs/threat-model.md) and [limitations](docs/limitations.md): what the protections don't do
- [Governance for regulated companies](docs/compliance-governance.md): using Cairnward as one layer of governance for in-house agents

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, checks and how to propose a change.

```bash
uv sync
```

```bash
uv run ruff check . && uv run ruff format --check . && uv run mypy
```

```bash
uv run pytest -q
```

The sandbox and browser tests skip when their prerequisites are missing, so a passing run
doesn't always mean they ran. See [CONTRIBUTING.md](CONTRIBUTING.md) for how to enable them, and
`uv run cairnward check` for the full real-model check on your machine.

## License

[Apache-2.0](LICENSE)
