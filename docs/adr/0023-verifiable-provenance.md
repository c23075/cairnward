# ADR-0023: Verifiable provenance from the audit log

- Status: Deferred (2026-11-28). Recorded so the design isn't lost; nothing is built.
- Date: 2026-11-28, made generic 2026-12-02
- Spec: §5.2, D49, D69, D79, D81; respects ADR-0017 (domain features stay in plugins)

## Context
People who route agents through Cairnward sometimes need to show someone else what passed
through it, and when, without handing over the whole log or the content of every conversation.
That someone may be an auditor, a reviewer, or the other side of a dispute. Examples:
- **Compliance audits.** An auditor asks which model calls and tool calls an agent made for one
  task, and whether a given file the agent wrote is the one that was approved. The owner wants
  to prove those records, and nothing else, without exposing other clients' traffic.
- **Disputes about what an agent did.** A record that a prompt or a file existed at a date, and
  has not changed since, settles who sent what, as long as it can be checked without trusting
  this machine.
- **Research workflows.** Disclosure guidance for AI-assisted work (September 2026) asks for the
  models, prompts, time and failed attempts behind a result. A dated, verifiable record of one's
  own prompts also helps in priority disputes over unpublished work. A research plugin, such as
  the literature-review plugin, would save its outputs through Cairnward and rely on these records.
- **Due diligence and OSINT.** A finding is worth what its sources are, and sources change or
  vanish. A snapshot of each source, saved as an artifact with its date, shows what was retrieved
  then, and selective disclosure lets a client check one finding without seeing other matters.
  Limits: egress records hosts, not full addresses or content, so the snapshot must be saved on
  purpose (a plugin's job); and pages read outside Cairnward, such as in a browser, aren't recorded.

The audit log already gives most of this:
- every effect is recorded before it happens, in a hash chain;
- model and tool calls carry `params_digest` and `result_digest`: prompts and replies are
  covered without storing text;
- a plugin's saves through `/cairnward/artifacts` are Git commits, each audited as an
  `artifact.write` record with its commit id;
- checkpoints are anchored to a private git repository (D49), optionally timestamped by an
  RFC 3161 authority (D69), and carry RFC 9162 Merkle roots (D79), so one record can be
  proved without the rest of the log;
- `cairnward-audit-rs` verifies an export independently (D81).

Gaps:
1. Digests are plain SHA-256. A short prompt or reply can be recovered by hashing guesses,
   so a digest is not a safe commitment to low-entropy content.
2. An `artifact.write` record holds the Git commit id. That binds the content only through
   Git's SHA-1 objects, and checking it needs the artifact repository. The record has no
   SHA-256 of the content that an outsider could check on its own.
3. No export bundles chosen records, their Merkle proofs and the matching vault plaintext for
   a third party such as an auditor or a reviewer.
4. Only traffic through Cairnward is recorded. Use of a provider's web app is not, and the log
   records the model name the API returned, not proof of which model ran.

## Options
1. Do nothing: anyone who needs this keeps their own records. Cheapest; no tamper evidence.
2. Generic core features, domain-specific parts in plugins: keyed or salted commitments for
   digests (salt kept in the vault, revealed with the plaintext); a SHA-256 content digest
   added to `artifact.write` records; a selective-disclosure export. A plugin, outside this
   repository as ADR-0017 requires, decides what it saves as artifacts: a compliance plugin its
   evidence files, a research plugin its drafts and checking reports.
3. Domain features in core (audit-report templates, research records): simplest to wire, but
   breaks ADR-0017 and makes Cairnward more than a gateway.

## Decision
Deferred. If taken up, option 2, because it keeps the core generic: every user gets safer
digests, checkable artifact records and selective disclosure, whatever their work.

## Consequences
- Salted digests change the record format: a new record version, old records still verifying,
  and `cairnward-audit-rs` updated in step.
- The content digest is an added field in `artifact.write` details; older records keep the
  commit id only.
- Revealing a record means revealing its salt and plaintext; locked or shredded conversations
  can no longer be revealed, which is the intended trade-off.
- The threat model says that a record shows what passed through Cairnward, not that nothing
  happened elsewhere.
- Follow-up when revived: a spec decision for the commitment scheme, tests that a guessed
  plaintext no longer matches a digest, and an export format the verifier can check.
