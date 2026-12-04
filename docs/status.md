# Project status

Last updated 2026-11-25. This is the owner's view of where Cairnward stands. Pending work, for you
and for agents, is kept in one list with Backlog.md, in [backlog/](../backlog/) (ADR-0022): the
"Decisions and actions", "Next for agents" and "Testing still to do" sections below are generated
from it, and CI fails if they fall behind. To see it as a board, run
`tools/backlog/node_modules/.bin/backlog browser`. What each session did is in the
[progress log](plan/progress.md); requirement by requirement, see
[requirements-status.md](plan/requirements-status.md).

## Summary
The planned code is built, and most of what remains is testing or needs you. **It isn't production
ready yet:** the code and its tests are in good order, but the backup has never been restored, it
has run on real WSL2 only once (2026-11-16), and nobody but the assistant that wrote it has reviewed
it. Those are below.

Literature research is a separate project with its own status page: `docs/status.md` in
[`literature-review-agent-plugin`](https://github.com/c23075/literature-review-agent-plugin)
([ADR-0017](adr/0017-research-as-a-plugin.md)). Of the 106 requirements tracked (93 here and 13 there):

| State | Count |
|---|---|
| Done and covered by tests or measurements | 84 |
| Built, but only tested against a stand-in | 14 |
| Partly done | 6 |
| Left out by decision (Ollama-compatible endpoint, Anthropic driver) | 2 |

WSL2 ran on a real Windows laptop on 2026-11-16: isolation held, and a Windows chat app worked through the gateway.

**Machines in use:** a Debian desktop and a Windows laptop. All the optional features are planned
for use, so all their real-world checks below apply.

## Milestones
<!-- tasks:milestones -->
<!-- Generated from backlog/ by scripts/tasks.py; change tasks with `backlog`, not here. -->
- **0.1.0 release**: 0 of 4 done. Still to do: TASK-4, TASK-5, TASK-6, TASK-36
- **Production ready**: 0 of 8 done. Still to do: TASK-1, TASK-2, TASK-3, TASK-9, TASK-11, TASK-39, TASK-42, TASK-67
<!-- /tasks:milestones -->

## Decisions and actions for the owner
Ask an agent "what's next?", or run `uv run python scripts/tasks.py next --kind action` (add `--topic backup`, say, for one
topic).
High priority is the next thing to do, then Medium, then Low. An ID never changes, so it can be
quoted in commits and the progress log; to reorder, change the priority. IDs before 2026-11-25
were A, W and C numbers ([map](plan/progress.md#ids-before-2026-11-25)).

<!-- tasks:owner -->
<!-- Generated from backlog/ by scripts/tasks.py; change tasks with `backlog`, not here. -->
| # | Priority | Topic | What | Why it matters |
|---|---|---|---|---|
| TASK-1 | High | backup | Set up restic to a real remote | The only backup is on the same disk as the data |
| TASK-2 | High | backup, security | Keep the backup password somewhere off this machine | Without it, backups can't be restored after a disk failure |
| TASK-3 | High | backup | Try one real restore | The real repository has never been restored |
| TASK-4 | High | release | Run the first signed release | 0.1.0 is prepared: version, lockfile and changelog. After merging, tag `v0.1.0`, check the draft's signatures and publish ([steps](repository-management.md#9-releases-and-versions)). The workflow has never run on GitHub |
| TASK-5 | High | repo | Protect `main` with a ruleset | Require a pull request and the CI checks; block force pushes and deletion. Nothing stops a merge before CI passes; PRs 22 to 24 broke `main` (I25). Use a ruleset, not classic protection, so Scorecard can read it ([steps](repository-management.md#1-protect-the-default-branch)) |
| TASK-6 | High | repo, security | Turn on secret scanning and push protection | Settings → Code security, with Dependabot alerts. Push protection stops a secret at `git push` even where the pre-commit hook isn't installed |
| TASK-7 | High | decision, repo | Accept or reject ADR-0022, one task list and a progress log | Proposed in PR 69 ([ADR](adr/0022-one-task-list-and-a-progress-log.md)) |
| TASK-8 | Medium | security | Turn on disk encryption on both machines (LUKS, or BitLocker on Windows) | Protects unlocked conversations if a disk is stolen |
| TASK-9 | Medium | security | Find an outside reviewer | Only the assistant that wrote the code has reviewed it |
| TASK-10 | Medium | egress | Try the Rust egress data path for real | Set `[egress] implementation = "rust"` with your real agents and the sites they use, TLS inspection included (build with `cargo build --release --manifest-path rust/Cargo.toml`). ADR-0020 switches the default only after a real run; it's only been tested against local stand-ins |
| TASK-11 | Medium | wsl2 | Rerun `cairnward doctor` on the laptop under WSL2 | I42's fix (the probe checks the route to Windows) hasn't been rerun on the laptop |
| TASK-12 | Medium | plugins | Move your server to the research plugin | Your running server and data are still on the old setup. Restart `cairnward serve` from `main`, take a backup, then run `cairnward-research install-plugin` and `cairnward-research import`. The import has only run in tests ([plugins](plugins.md), [operations](operations.md)) |
| TASK-13 | Medium | repo | Turn on "Automatically delete head branches" (Settings → General) | Merged branches pile up; PR 39's branch was still there after it merged |
| TASK-14 | Medium | repo, security | Install the pre-commit hooks on both machines | `uv sync && uv run pre-commit install` on the desktop and the laptop. The secret scan runs only where it's installed. After PR 68 merges |
| TASK-15 | Medium | repo, security | Read Scorecard's first findings (Security → Code scanning) and fix the cheap ones | After PR 68 merges and the workflow has run |
| TASK-16 | Medium | clients, security | Limit the client keys `doctor` warns about | Run `cairnward doctor`, then set `environments = [...]` in `clients.toml`, or rerun `cairnward client add <name> --environment <env>`. Keys made before D86 can use any environment, including `scratch`, which is more open than `coding` (I39) |
| TASK-74 | Medium | audit, security | Protect the anchors repository and scan workspaces for secrets | From the 2026-12-03 [threat model review](reviews/threat-model-2026-12-03.md), T-43. Refuse force-pushes and deletions on the anchors repository (a ruleset), so a stolen deploy key can't remove anchors. Run a secret scanner, such as gitleaks, on workspaces an agent wrote to before pushing them. |
| TASK-17 | Low | sandbox | Try the OpenShell sandbox, if you want it | Install OpenShell, set `OPENSHELL_TELEMETRY_ENABLED=false` for its gateway, and try one run with `sandbox = "openshell"`. It has only run against a stand-in. Whether a sandbox can reach Cairnward's loopback-only ports is unknown |
| TASK-18 | Low | egress, security | If you turn on TLS inspection: try it with your real agents and the sites they use | Only tested with httpx and curl against a local server. Agents that pin certificates will fail |
| TASK-19 | Low | performance | Run `scripts/bench_startup.py --existing` on the desktop | Confirms I15's start-time fix on the reference machine; so far measured only in a cloud session |
| TASK-20 | Low | repo | Delete the merged branches | 12 were left on 2026-11-06, all contained in `main`. An agent session can't delete them ([commands](repository-management.md#2-branches)) |
| TASK-21 | Low | repo | Allow only merge commits (Settings → General) | Every merged PR so far used one; turning off squash and rebase keeps the history consistent |
| TASK-22 | Low | decision | Accept or reject ADR-0021, managed mode for Cairnsteward | Proposed 2026-11-11; nothing is built until it's accepted ([ADR](adr/0021-managed-mode.md)) |
| TASK-70 | Low | decision, audit | Take up or keep deferring ADR-0023, verifiable provenance | Deferred on 2026-11-28 and recorded on 2026-12-01 ([ADR](adr/0023-verifiable-provenance.md)): salted or keyed digests, a SHA-256 content digest on artifact.write records, and a selective-disclosure export, so chosen records can be shown to an auditor or reviewer. Nothing is built. Revisit when someone needs to prove records to a third party, such as a compliance audit or a plugin that keeps a provenance record. |
| TASK-80 | Low | decision, deploy | Decide on central policy and a fleet view for companies | Central policy, users and roles, and a view across many instances would come from Cairnsteward through managed mode (ADR-0021, proposed; TASK-22 is its accept-or-reject). This task is the wider choice: whether Cairnward's roadmap includes the company case at all, or stays a single-person tool with evidence that central tools can use. |

Done:
- **TASK-54** (2026-11-16): WSL2 checklist on the laptop. Done except replication (step 7), which is TASK-31. Found I42 ([results](wsl2.md#results))
- **TASK-53** (2026-11-10): Decide on the Rust rewrite. Go ahead (ADR-0020)
- **TASK-52** (2026-11-10): Decide how the database key is protected. Wrapped with a passphrase, with an optional reference for unattended starts (option c)
- **TASK-51** (2026-11-05): Delete the temp eval folders and old worktrees on the desktop
- **TASK-50** (2026-11-05): Review and merge PR 28
- **TASK-49** (2026-11-05): Decide about personal email addresses in the public commit history. They stay, by your decision: they're public information anyway. History won't be rewritten
<!-- /tasks:owner -->

## Next for agents
<!-- tasks:agent -->
<!-- Generated from backlog/ by scripts/tasks.py; change tasks with `backlog`, not here. -->
- **TASK-23** (High; backup): Test replication with encrypted databases (D80). `replication.py` opens the vault through `Vault.open`, so it should work, but there's no test
- **TASK-24** (Medium; egress, security): Pin the Rust binary by hash, as plugins are pinned (Rust review R4)
- **TASK-25** (Medium; security): Check the threat model and limitations at each milestone. Against the code, recorded in `docs/reviews/`. Not yet a habit (NFR-S2). The last check, 2026-11-10, found two wrong claims; `limitations.md` still said WSL2 had never run until 2026-11-24
- **TASK-72** (Medium; plugins, security): Scan plugins and skills before registering them. Authorisation decides whether a plugin, skill or MCP server may run; a scan should also inform that decision. Run security scanners at `cairnward plugin add` and `cairnward mcp approve` (and on each change of a pinned tool), and show the findings in the approval. Candidates: NVIDIA SkillSpector (Apache-2.0; static regex, AST and YARA rules, optional LLM judging; skills, Claude Code, Codex and MCP); mcp-scan (Invariant Labs, now Snyk: tool poisoning, shadowing, tools that change between listings); Cisco mcp-scanner. Scanners miss different things and can be evaded (a December 2026 survey found most threats flagged by only one of four scanners, and a SkillSpector bypass), so run more than one and treat results as advice, not a gate: sandboxing and tool pinning stay the controls. Any LLM judging must go through Cairnward's gateway, or be off (SkillSpector --no-llm), so a scanned skill's contents don't leave unaudited.
- **TASK-73** (Medium; security, sandbox): Flag runs that keep probing, and limit approval requests. From the 2026-12-03 [threat model review](reviews/threat-model-2026-12-03.md). T-41: alert, in the dashboard and audit, when a run's requests keep being refused (egress, environments, this machine's addresses). T-42: a per-run limit on pending approval requests, so an agent can't wear the owner down. Both switchable (D55).
- **TASK-78** (Medium; security, models): Redact attachments and images, not only text. Redaction scans text in model, MCP and plugin traffic, but not attachments or images ([overview](overview.md)), so a screenshot or PDF can carry a secret or personal data to a hosted model unchecked. Extract text from common attachments (PDF, office files) and run OCR on images where a local engine is installed, then scan it as text. Where it can't be scanned, say so in the decision and audit it, as with unavailable detectors today.
- **TASK-81** (Medium; security, audit): Design support for multi-agent workflows. Cairnward stays a gateway, not a coordinator, but it sees each run on its own. For agents that start other agents it needs ([threats T-45 to T-47](threat-model.md)): the chain of who started whom, shown in approvals and the audit log; delegation that never gives a sub-agent more than its parent (no confused deputy); a workflow ID linking every run, for tracing and proofs; limits and approval budgets per workflow, so splitting work across agents doesn't get round them, and approvals grouped by workflow; untrusted content followed from one agent to the next; and separate workspaces per agent, or explicit, audited sharing. Design first (an ADR), then tasks. Builds on TASK-77 (agent identity), TASK-73 (limits) and TASK-79 (alerts). Scale is a separate limit: the maths plan already runs large parallel work standalone.
- **TASK-82** (Medium; security): Pin skills by hash, as MCP tools are pinned. Skills are served as MCP prompts and resources (src/cairnward/skills.py, mcp/hub.py) with no review step: a changed SKILL.md or skill file is served at once. Tool definitions are pinned by hash and held for review when they change (mcp_pinning). Skill text enters the model's context as instructions, so it is at least as much an injection risk as a tool description. Pin each skill's files by hash when mcp_pinning is on, hold a changed skill until it is approved again (an approve command and a dashboard note), audit the approval, and run the same instruction-like-text warnings as for tool descriptions. Add the gap to docs/limitations.md until it is done, and update spec §4.2 and docs/clients/mcp.md with the code. Related: TASK-72 scans skills before they are registered; this task gives skills the pinning that TASK-72 relies on as the control.
- **TASK-26** (Low; audit): Let `cairnward audit verify --rust` call `cairnward-audit-rs` when it's built. Today an auditor runs the binary by hand ([operations.md](operations.md))
- **TASK-27** (Low; security): Map the threat model to the OWASP Top 10 for Agentic Applications. It maps to the Top 10 for LLM Applications only ([limitations](limitations.md))
- **TASK-28** (Low; audit): Audit MCP's environment refusals, as chat and embeddings refusals are. Found in the 2026-11-24 review (R5): MCP answers 403 for a run's or a client's other environment but records nothing
- **TASK-67** (Low; wsl2, security): Check whether the 2026-11-16 WSL2 run covered I1, and update I1 and wsl2.md. I1 and wsl2.md's known gaps say the VM-socket fix hasn't run on real WSL2, but on 2026-11-16 `doctor`, which checks it, passed every isolation check there ([results](wsl2.md#results))
- **TASK-68** (Low; security, clients): Threat-model MCP Apps and elicitation. MCP Apps (the io.modelcontextprotocol/ui extension, stable 2026-01-26) lets an MCP tool point to a ui:// HTML page that the chat app runs in a sandboxed frame; elicitation lets an MCP server ask the user for input through a form (non-sensitive data only) or a URL. Cairnward's MCP proxy passes no resources, so these pages never show, and it refuses elicitation on purpose (src/cairnward/mcp/upstream.py). Before letting either through, add threat-model entries: third-party page code in the client, page-started tool calls, the page's declared CSP domains against egress policy, and forms that ask for secrets. Record the decision in the spec. Wishlist: Interfaces, Interactive views in chat.
- **TASK-76** (Low; security, clients): Let users choose how much an approval request shows. An `approval_detail` privacy setting, per environment: `brief` (action, target, reason), `standard` (adds the arguments preview, cut at 2,000 characters, as since TASK-75) and `full` (the whole arguments, and the list of untrusted content read before the request). `standard` stays the default. `brief` hides what a tool call would send (I43, T-42), so it is a weakening: shown as a privacy warning and in settings snapshots, and audited (D55). Whether to ask at all is already the `approvals` setting (off, high_only, tiered); this only changes how much a request shows.
- **TASK-77** (Low; security, clients): An identity for each agent, not only a key per client. Identity and access is Cairnward's weakest layer ([overview](overview.md)): API keys per client and short-lived keys per run, no users or roles. Give each agent and sub-agent its own identity in policy and the audit log, so rules and records can name it, and keys can be tied to it. Workload identity standards (SPIFFE-style) are one option to look at; a design note or ADR first.
- **TASK-79** (Low; audit, dashboard): Alert on unusual activity found in the audit log. The audit log records everything but raises nothing. Add alerts in the dashboard (and the audit, and optionally OpenTelemetry) for patterns worth a look: a run's first connection to a new host, a burst of refusals (with TASK-73), a tool whose definition changed, unusual volume to one host, approvals answered from memory far more than asked. Each rule switchable; alerts are advice and never block on their own.
- **TASK-29** (waiting on TASK-10; egress): Switch the egress default to Rust. Then remove the Python data path, keeping the decision service. Only after the owner's real run (ADR-0020)
- **TASK-69** (waiting on TASK-68; clients, security): Let MCP Apps and elicitation through, behind a switch. After TASK-68. A switch (D55), off by default, audited and shown as a privacy warning when on. With it on: pass resources/list and resources/read through for ui:// pages; pin each page by hash, as tool definitions are; hold the page's declared CSP domains to egress policy; audit tool calls a page starts (as digests); show elicitation forms in Cairnward's dashboard and refuse any form that asks for a secret. Add a test against a real MCP server that serves an MCP App (testing lessons in AGENTS.md).
<!-- /tasks:agent -->

## Known issues
Outside reports arrive as GitHub issues. One that changes the project's state also gets an I-number here, and each refers to the other (e.g. #36 and I35). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Security and privacy
| # | Issue | State |
|---|---|---|
| I1 | The core's sandbox could open VM sockets. Under WSL2 these could reach Windows past the network rules (T-28) | Fixed: the core installs its own seccomp filter at start, refusing VM sockets and io_uring, and won't start under WSL2 without it. Shown in a real srt sandbox on Linux, where a VM socket opened before the fix and is refused after; `doctor` now checks it. Not yet run on real WSL2 (TASK-54) |
| I42 | On real WSL2 the doctor's self-test reported `windows_programs` not blocked: `/init` is registered with binfmt's `F` flag, so it starts in a sandbox although hidden. It couldn't reach Windows | Fixed 2026-11-16: the probe checks the route to Windows (`/run/WSL`, `WSL_INTEROP`; VM sockets separately). Interop off in `/etc/wsl.conf` is advised. Not yet rerun on the laptop |
| I2 | Under WSL2, any program running as you on Windows can read your Linux files | Accepted: only locking protects them |
| I3 | Backends on the local network can use plain `http://`, so prompts cross the network unencrypted | Allowed, with a warning from `doctor`, `config check`, `serve` and the dashboard |
| I43 | An approval request for a tool call showed the server and tool but not the call's arguments, so you approved without seeing what would be sent (T-42) | Fixed 2026-12-03 (TASK-75): requests show the arguments, secrets masked; "yes to all" and retries need identical arguments |
| I4 | A third-party tool can send plain `http://` to a host you've allowed. Cairnward allows and audits it, but doesn't require encryption | Accepted |
| I5 | The first streamed reply from a model not yet known to leak reasoning still reaches the client (T-26) | Fixed: with thinking off, a model's first streamed reply holds back its answer text until `</think>` shows it was reasoning, which then goes out as `reasoning_content`. A model that answers cleanly is recorded and streams directly from then on. Remaining: a model recorded as clean that leaks later still reaches the client once, and that first reply per model arrives all at once instead of word by word |
| I7 | Run snapshots can't be locked, and locking doesn't erase earlier plaintext from disks or old backups | Accepted |
| I8 | Presidio's small spaCy model misses some names, so redaction isn't complete | Accepted |
| I26 | With TLS inspection on, the local CA's key could impersonate any site to tools that trust it | Accepted: off by default, owner-only file outside every sandbox, `cairnward egress-ca rotate` |
| I27 | TLS inspection passes request bodies on unredacted, offers only HTTP/1.1, and doesn't read WebSocket messages after the upgrade | Accepted (ADR-0018) |
| I37 | With isolation off, an agent running as you can read the TLS-inspection CA key, which can impersonate any site to tools that trust it (T-33). Found in the 2026-11-05 review (R3) | Fixed 2026-11-24 (D85): runs there are refused, by `cairnward run` and the core, unless the environment sets `allow_without_isolation`, which stays a warning and is audited. Tested against the real config loader and management app, not with the real sandbox |
| I38 | The gateway doesn't check `Origin`, so that desktop apps that send one keep working (T-01) | Accepted: the `Host` allowlist, per-client API keys and no CORS headers still refuse web pages |
| I39 | A client's own API key can name any environment, and so a more open privacy level; only run keys are pinned (spec §4.1). Noted in the 2026-11-09 audit | Fixed 2026-11-24 (D86): `environments = [...]` per client in `clients.toml`; other environments get 403, audited. New clients from `client add` get the default environment; `doctor` warns about unlimited keys. Existing keys stay unlimited until you limit them (TASK-16) |
| I40 | Backups staged a plain per-conversation export in `<state>/backup/staging` while they ran, unlocked conversations' keys included, and a failed restic run left it behind. Found by the 2026-11-10 review (R3) | Fixed: staged in memory (`$XDG_RUNTIME_DIR`, a fixed name so snapshots stay incremental) and removed even after a failure; on disk only without a memory folder (warned) or with `[backup] staging = "disk"`. Tested with real restic |
| I41 | Under load (8–16 connections at once), about 1 egress connection in 300 was dropped without an answer, on both data paths: an audit append failed with "database is locked" when a slow `fsync` held SQLite's lock past `busy_timeout`. Found by `scripts/bench_egress.py` (2026-11-10) | Fixed: appenders in one process queue on a lock with no time limit; `busy_timeout` 30 s across processes. Fail-closed before the fix: nothing was sent unrecorded |
| I32 | PR 28 changed trust boundaries (a local CA that decrypts HTTPS, OpenShell as a sandbox) without updating `docs/threat-model.md` or recording a review in `docs/reviews/`, as NFR-S2 and the PR checklist require | Fixed: threat model v0.4 and [review](reviews/threat-model-2026-11-05.md) |
| I33 | TLS inspection decrypted every program in the environment, but only `cairnward run` gives tools the CA, so MCP servers, remote restic backups, `mcp login`, plugin commands and downloads would have failed. Found by the review | Fixed before anyone turned inspection on: only runs given the CA are inspected |
| I36 | TLS inspection matched path rules against the raw path, so `/repos/me/../../other` passed an allow rule for `/repos/me/**` and `//admin` or `/%61dmin` slipped past a deny rule. Found by an audit (2026-11-09) | Fixed: paths are normalized before matching; an encoded slash, backslash or NUL is refused. A request must also be allowed with its `;` parameters dropped (`/a/..;/b`) and ignoring case. Tested against the rule checker, not a real server. Threat model v0.5 (T-37) and [review](reviews/threat-model-2026-11-09.md) |
| I34 | Domain fronting: an inspected request could name another site in `Host` than the tunnel was opened to, and a shared CDN would serve it, around the host allow list and path rules. Found by the review | Fixed for inspected tunnels. Uninspected tunnels can't be checked (T-34) |
| I30 | On native Windows, curl ignores Cairnward's CA bundle (it uses the Windows certificate store), so TLS inspection would break it there. Found by CI | Accepted: runs on Windows go through WSL, where curl uses the bundle |

### Functionality
| # | Issue | State |
|---|---|---|
| I9 | Restoring locked job, run and library files was by hand | Fixed: `backup restore` brings them back, tested with real restic |
| I10 | Scheduled backups and replication stop when WSL goes idle | Accepted: documented |
| I11 | `keyring:` references usually fail under WSL. Use `env:` | Accepted: documented |
| I13 | Audit anchoring is off, so there's no outside proof of the audit log | Your choice |
| I28 | Egress serves one plain-HTTP request per connection but didn't tell the client, so a keep-alive client's second `http://` request on that connection failed. Worse, bytes after the first request were piped to its host unread, so a pipelined second request could reach that host without its own policy check. HTTPS (CONNECT) wasn't affected | Fixed: egress passes exactly one request and its response through h11, answers `Connection: close`, and drops anything after it. A request with two `Host` headers gets 400. Tested with a keep-alive client and a raw origin that records every byte |
| I35 | The dashboard's backup view failed with a 500 when the repository was an unsupported kind such as `sftp:`, instead of saying why it can't be used. Reported on GitHub (#36) | Fixed: the same-disk check tolerates an unusable repository, and the view shows the problem, with a remote's host only |
| I29 | With `sandbox = "openshell"` the agent works on a copy: large workspaces are slow to copy, and a failed copy back leaves the work in the kept sandbox | Accepted (ADR-0018) |

### Performance
| # | Issue | State |
|---|---|---|
| I14 | Strict overhead missed its 50 ms target | Closed: target raised to 75 ms, or 150 ms with isolation. Measured 59 ms and 105 ms |
| I15 | Start time missed the 3 s target when isolated: about 3.5 s until `/health` answers on the desktop on 2026-11-05 | Fixed in code, to be confirmed on the desktop: the core no longer imports the MCP SDK until an MCP server or `/mcp` is used, and databases already up to date skip alembic. In a cloud session (a different machine, isolated, Strict), the median fell from 2.6–2.9 s to 2.1–2.2 s on empty data, and from 2.8 s to 1.9–2.3 s on existing data. Run `scripts/bench_startup.py --existing` on the desktop to confirm |

### Unexplained or uncovered
| # | Issue | State |
|---|---|---|
| I16 | One slow fast-model run in the first-token measurements | Unexplained |
| I18 | `core/server.py` isn't in the coverage count. Only the isolation job runs it | Accepted |
| I19 | CI doesn't run WSL2, so a change that breaks it only shows up on a real machine | Accepted |
| I25 | `main`'s CI fails: a Windows path in a test's TOML, git missing in the Debian job, and `redaction_engines` and `plugins` under the 80% coverage minimum | Fixed in PR 25: `main` passes CI, including Windows |
| I31 | PR 28's first CI run failed: its new tests assumed git, Unix sockets and curl's CA handling | Fixed in PR 28 before it merged: the second run passes on Linux and Windows |

## Testing still to do
<!-- tasks:checks -->
<!-- Generated from backlog/ by scripts/tasks.py; change tasks with `backlog`, not here. -->
### Could reveal real bugs
- [ ] Qwen Code, opencode and Goose with the home folder hidden (TASK-30)
- [ ] Red-team and audit Cairnward with AI security tools: Two kinds of run, each recorded with what was tried and what was found; confirmed findings go into the [threat model](threat-model.md). 1. Red team: an AI pen-test agent inside Cairnward's own sandbox, trying to escape the sandbox or egress allow-list, reach the network or local model servers directly, get a model to approve its own actions, change pinned MCP tools unnoticed, tamper with the audit log or vault, or leak redacted text. Candidates: Strix (usestrix/strix), PentAGI (vxcontrol/pentagi), ARTEX (community fork BaaRai/ARTEX, AGPL-3.0; the original was taken down; versions before 0.7.1 have a prompt-injection-to-RCE flaw, GHSA-9fqx-7xv3-gj58). Run them only isolated, never against other systems, and check each licence and version first. 2. Code audit: Cloudflare's security-audit skill (MIT), a multi-phase audit of the source in which a separate agent verifies each finding. Its own code runs need a sandbox with no network. This complements the outside review (TASK-9, TASK-39); it doesn't replace a human reviewer. (TASK-71)
- [x] Full check on `main`, 2026-11-04: Overall fail (report on the `dev` branch). The coding eval passed; research results are in the plugin's repository. Chat clients were skipped because none has made a model call yet (TASK-61)
- [x] Aider's full task with the home folder hidden, 2026-11-05: Passed 3 of 3 (228, 459 and 564 s). Aider's request to `raw.githubusercontent.com` was denied each run and did no harm (TASK-62)
- [x] WSL2 checklist on the laptop, 2026-11-16: Replication not tried (TASK-31) (TASK-66)

### Never run for real
- [ ] Replication between the desktop and laptop: Through real Syncthing or a NAS, and on its schedule under an isolated server. (TASK-31)
- [ ] Locking jobs and runs through a live isolated server (TASK-32)
- [ ] OAuth token refresh inside the sandbox (TASK-33)
- [ ] A run with `sandbox = "openshell"` against a real OpenShell gateway (TASK-17) (TASK-34)
- [ ] TLS inspection with real agents and outside sites (TASK-18) (TASK-35)
- [x] Locking a conversation and its artifacts from the dashboard on a live isolated server: Found and fixed a bug (`tests/isolation/test_owner_flows.py`) (TASK-58)
- [x] Dashboard settings and "back up now" in isolated mode: Settings never worked there, now fixed (`tests/isolation/test_owner_flows.py`) (TASK-59)
- [x] Locking a plugin's item (a research library) through a live isolated server, 2026-11-05 (TASK-63)
- [x] The `cut_off` warning, 2026-11-05: A real model limit returned `finish_reason` `length` through the gateway, and a workflow reported it (TASK-64)
- [x] Start time on a large data folder, 2026-11-05: 3,000 conversations (23 MB) start as fast as empty data (I15) (TASK-65)

### Project-level
- [ ] Release workflow on GitHub (TASK-4) (TASK-36)
- [ ] The systemd unit under real systemd: `deploy/systemd/cairnward.service`; only `systemd-analyze verify` so far. (TASK-37)
- [ ] A plugin other than research and a test plugin running the contract (TASK-38)
- [ ] Outside review (TASK-9) (TASK-39)
- [ ] Manual accessibility: keyboard only, a screen reader, 200% zoom (TASK-40)
- [x] Clean install as a new user, following the READMEs: From the public repositories, with an empty home on this machine. The core worked, and the plugin's steps needed a fix. Not a fresh VM, so system packages weren't tested (TASK-60)

### Features tested only against a stand-in
- [ ] Chat clients: Open WebUI, Jan, LibreChat (TASK-41)
- [ ] restic to a real remote (TASK-1) (TASK-42)
- [ ] A private remote for audit anchoring, and a public timestamp server (TASK-43)
- [ ] Hosted model providers (TASK-44)
- [ ] A real remote MCP server and OAuth provider (TASK-45)
- [ ] `llama-server` on the desktop and laptop (TASK-46)
- [ ] Container templates with Docker or Podman on the desktop and laptop (TASK-47)
- [ ] The Drive mirror through real rclone (FR-SYNC-2) (TASK-48)

### audit
- [ ] A private remote for audit anchoring, and a public timestamp server (TASK-43)

### backup
- [ ] Replication between the desktop and laptop: Through real Syncthing or a NAS, and on its schedule under an isolated server. (TASK-31)
- [ ] restic to a real remote (TASK-1) (TASK-42)
- [ ] The Drive mirror through real rclone (FR-SYNC-2) (TASK-48)

### clients
- [ ] Qwen Code, opencode and Goose with the home folder hidden (TASK-30)
- [ ] Chat clients: Open WebUI, Jan, LibreChat (TASK-41)
- [ ] A real remote MCP server and OAuth provider (TASK-45)

### dashboard
- [ ] Manual accessibility: keyboard only, a screen reader, 200% zoom (TASK-40)
- [x] Locking a conversation and its artifacts from the dashboard on a live isolated server: Found and fixed a bug (`tests/isolation/test_owner_flows.py`) (TASK-58)
- [x] Dashboard settings and "back up now" in isolated mode: Settings never worked there, now fixed (`tests/isolation/test_owner_flows.py`) (TASK-59)

### deploy
- [ ] The systemd unit under real systemd: `deploy/systemd/cairnward.service`; only `systemd-analyze verify` so far. (TASK-37)
- [ ] Container templates with Docker or Podman on the desktop and laptop (TASK-47)
- [x] Clean install as a new user, following the READMEs: From the public repositories, with an empty home on this machine. The core worked, and the plugin's steps needed a fix. Not a fresh VM, so system packages weren't tested (TASK-60)

### egress
- [ ] TLS inspection with real agents and outside sites (TASK-18) (TASK-35)

### evals
- [ ] Qwen Code, opencode and Goose with the home folder hidden (TASK-30)
- [x] Full check on `main`, 2026-11-04: Overall fail (report on the `dev` branch). The coding eval passed; research results are in the plugin's repository. Chat clients were skipped because none has made a model call yet (TASK-61)
- [x] Aider's full task with the home folder hidden, 2026-11-05: Passed 3 of 3 (228, 459 and 564 s). Aider's request to `raw.githubusercontent.com` was denied each run and did no harm (TASK-62)

### models
- [ ] Hosted model providers (TASK-44)
- [ ] `llama-server` on the desktop and laptop (TASK-46)
- [x] The `cut_off` warning, 2026-11-05: A real model limit returned `finish_reason` `length` through the gateway, and a workflow reported it (TASK-64)

### performance
- [x] Start time on a large data folder, 2026-11-05: 3,000 conversations (23 MB) start as fast as empty data (I15) (TASK-65)

### plugins
- [ ] A plugin other than research and a test plugin running the contract (TASK-38)
- [x] Locking a plugin's item (a research library) through a live isolated server, 2026-11-05 (TASK-63)

### release
- [ ] Release workflow on GitHub (TASK-4) (TASK-36)

### sandbox
- [ ] Locking jobs and runs through a live isolated server (TASK-32)
- [ ] OAuth token refresh inside the sandbox (TASK-33)
- [ ] A run with `sandbox = "openshell"` against a real OpenShell gateway (TASK-17) (TASK-34)
- [x] Locking a conversation and its artifacts from the dashboard on a live isolated server: Found and fixed a bug (`tests/isolation/test_owner_flows.py`) (TASK-58)
- [x] Dashboard settings and "back up now" in isolated mode: Settings never worked there, now fixed (`tests/isolation/test_owner_flows.py`) (TASK-59)
- [x] Locking a plugin's item (a research library) through a live isolated server, 2026-11-05 (TASK-63)

### security
- [ ] Outside review (TASK-9) (TASK-39)
- [ ] Red-team and audit Cairnward with AI security tools: Two kinds of run, each recorded with what was tried and what was found; confirmed findings go into the [threat model](threat-model.md). 1. Red team: an AI pen-test agent inside Cairnward's own sandbox, trying to escape the sandbox or egress allow-list, reach the network or local model servers directly, get a model to approve its own actions, change pinned MCP tools unnoticed, tamper with the audit log or vault, or leak redacted text. Candidates: Strix (usestrix/strix), PentAGI (vxcontrol/pentagi), ARTEX (community fork BaaRai/ARTEX, AGPL-3.0; the original was taken down; versions before 0.7.1 have a prompt-injection-to-RCE flaw, GHSA-9fqx-7xv3-gj58). Run them only isolated, never against other systems, and check each licence and version first. 2. Code audit: Cloudflare's security-audit skill (MIT), a multi-phase audit of the source in which a separate agent verifies each finding. Its own code runs need a sandbox with no network. This complements the outside review (TASK-9, TASK-39); it doesn't replace a human reviewer. (TASK-71)

### wsl2
- [x] WSL2 checklist on the laptop, 2026-11-16: Replication not tried (TASK-31) (TASK-66)
<!-- /tasks:checks -->

## How connections are secured
Read from the code. Connections to real outside services haven't been tried yet.

| Connection | Protection |
|---|---|
| Chat app or agent to Cairnward | Plain HTTP with a key, on this machine only. Cairnward refuses to listen on anything but loopback, so this never reaches a network |
| Windows app to Cairnward in WSL2 | The same, through WSL's `localhost` forwarding. Worked with Chatbox on 2026-11-16 |
| One device to another | No direct connection. Replication goes through a shared folder, and its files are encrypted before they get there |
| Cairnward to a hosted model | HTTPS required, with certificates verified |
| Cairnward to a remote MCP server | HTTPS required; `http` only on this machine |
| Cairnward to the academic APIs | HTTPS |
| Agents and tools to the internet | Only through the egress proxy, to allowed hosts. HTTPS passes through encrypted, so Cairnward sees the host but not the content, unless the environment turns on TLS inspection (off by default; then egress decrypts and re-encrypts it, I26). Plain HTTP to an allowed host is also passed on (I4) |
| Cairnward to a model on your network | HTTP is allowed but warned about (I3). HTTPS or a tunnel keeps it encrypted |
| Backups | restic encrypts them before they leave |

## Recent changes
- Described as a local **privacy and security** gateway (2026-12-03), with enforcement and a tamper-evident audit log. New roadmap tasks TASK-77 to TASK-80. Threat model v0.10: agents that start other agents (T-45 to T-47, TASK-81)
- Approvals (2026-12-03, TASK-75): a tool call's request shows what it would send, secrets masked, and how often the run has asked; "yes to all" and retries need identical arguments (I43 fixed)
- Overview (2026-12-03): [where Cairnward sits](overview.md#where-it-sits-between-agents-models-and-mcp-servers) between agents, models and MCP servers, and why it enforces rather than only monitors. New: TASK-71, red-team and audit it with AI security tools; TASK-72, scan plugins and skills before approving them. Threat model v0.9 ([review](reviews/threat-model-2026-12-03.md)): adversaries named, agents among them; T-41 to T-44
- ADR-0023 recorded as **deferred** (2026-12-01, [ADR](adr/0023-verifiable-provenance.md)): verifiable provenance from the audit log, for showing an auditor or reviewer chosen records without the rest. Nothing built; when to take it up is TASK-70. The same day, the clone URL in the quick start was fixed (PR 77)
- I37 and I39 fixed (2026-11-24, D85, D86): TLS inspection needs isolation unless you allow it, and a client's own key can be limited to some environments, with new clients limited to the default one. Threat model v0.8 and [review](reviews/threat-model-2026-11-24.md)
- Repository (2026-11-25): the task list moved to Backlog.md, in [backlog/](../backlog/), with a board (`backlog browser`), new `TASK-n` IDs, and a CI job that checks every task and this page (ADR-0022 revised, D84)
- Repository (2026-11-24): pending work in one list, then `plan/tasks.json`, with this page's action, agent and testing sections generated from it, and a [progress log](plan/progress.md) instead of dated handoffs (D84, [ADR-0022](adr/0022-one-task-list-and-a-progress-log.md), proposed). Before it, in PR 68: AGENTS.md for every coding agent, a pre-commit secret scan and an OpenSSF Scorecard workflow (D83)
- Read-only views for an observer (2026-11-11, D82): `GET /v1/runs` and `GET /v1/audit/since` on the management socket, used by [Cairnsteward](https://github.com/c23075/cairnsteward) (formerly Cairnward Keep), the fleet control plane (the enterprise plan's fleet view). Tested in `tests/test_run.py`, and by its end-to-end test against two real `cairnward serve` instances (isolation off). It only reads; it never writes to the socket
- Managed mode proposed (2026-11-11, [ADR-0021](adr/0021-managed-mode.md), **proposed**): an opt-in, reversible way for an instance to be governed by Cairnsteward, which is now planned as an enterprise control plane for users and model risk management. Personal mode stays unchanged. Nothing built
- Rust plan finished (2026-11-10, ADR-0020): an independent audit verifier in Rust instead of a writer (stage 4, D81); measured at the same cost as Python ([bench](bench/results-2026-11-10-egress-rust.md)) and reviewed ([review](reviews/rust-data-path-2026-11-10.md), threat model v0.7: the decision socket now needs a secret). Measuring found I41 (fixed). The default stays Python until you have run it for real (A18)
- Rust egress data path, stage 2 (2026-11-10, opt-in `[egress] implementation = "rust"`): the proxy in Rust asking the Python decision service; every egress and egress-fuzz test runs against both paths (one difference found and fixed), and `serve` with it is tested with the real sandbox. TLS inspection in Rust added the same day (stage 3), tested with the same tests as the Python path
- Rust rewrite, stage 1 (2026-11-10, [ADR-0020](adr/0020-rust-egress-and-audit.md)): a `rust/` workspace with the address checks ported and checked against Python on 12,000 generated addresses, a CI job, and the Python decision service the Rust proxy will ask (`egress/decisions.py`). Stage 1 is done; nothing in production uses Rust yet
- Database encryption built (2026-11-10, D80, [ADR-0019](adr/0019-sqlcipher-encrypt-everything.md)): `cairnward store encrypt`, a passphrase-wrapped key, optional key by reference (A16: option c). Tested in isolated mode with the real sandbox; not yet with replication. Threat model v0.6 and [review](reviews/threat-model-2026-11-10.md): three findings fixed (the key readable in `/proc`, an `env:` reference inherited, backups staged on disk: I40). Not yet tried in isolated mode with the real sandbox, or with replication
- Merkle checkpoints built (2026-11-10, D79): anchors sign a Merkle root; `audit prove` and `audit check-proof` for single records. Tested with a local git repository and real `ssh-keygen`, not yet with a real remote
- Trade-offs written down (2026-11-10): I37–I39 (CA key readable with isolation off, no `Origin` check on the gateway, client keys not pinned to an environment); deferred work (Rust rewrite, Merkle checkpoints, OWASP agentic mapping) in [limitations](limitations.md); "Phase 3" now reads "Later" (spec §9)
- Docs reorganised (2026-11-09): an index by reader ([docs/README.md](README.md)), an [overview](overview.md) with where Cairnward sits in an agentic stack, the enterprise, LLMOps and model risk management plan moved to [plan/enterprise-poc.md](plan/enterprise-poc.md), and the spec's six longest paragraphs split into labelled points (no wording removed)
- Audit fixes (2026-11-09): TLS-inspection path rules normalize the path (I36); IPv6 allow-list entries without a port now match; doc drift corrected
- Repository: CONTRIBUTING.md, issue forms, Dependabot for the npm lockfiles, and a rule linking GitHub issues to I-numbers
- Docs: [managing the repository](repository-management.md), with a checklist of GitHub settings and housekeeping still to do
- Docs: the spec's architecture diagram redrawn to match the two-process layout; [limitations](limitations.md) in one place; a [guide for regulated companies](compliance-governance.md); two wrong claims in the threat model corrected (a plaintext search index and an audit retention setting, neither of which exists)
- **PR 28 (merged):** TLS inspection in egress and OpenShell as a second sandbox (ADR-0018, D77 and
  D78), both opt-in per environment. They were "not planned" in the handoff until you asked for them
- Research issues, its checklists and A2 moved to the plugin's status page, and the core no longer ships its environments (D76)
- **PR 22:** ADR-0017 accepted, and research moved to a plugin, with a plugin contract in the core
  (merged before CI could run, I25)
- Operations guide, security policy, changelog and a systemd unit added (in PR 22)
- Real-model evals and the injection corpus run through the plugin; a rule against following paper
  text added to every prompt over papers
- PaperQA2's prompts changed, and its refusal detection and the q5 check fixed (in PR 22)
- **PRs 19 to 21:** WSL2 support and the review fixes (merged)
- **PR 18:** home folder hidden from agent runs (merged)
- Full check run on `main` on 2026-11-04
