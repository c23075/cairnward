# ADR-0023: Research provenance from the audit log

- Status: Deferred (2026-11-28). Recorded so the design isn't lost; nothing is built.
- Date: 2026-11-28
- Spec: §5.2, D49, D69, D79, D81; respects ADR-0017 (research stays a plugin)

## Context
AI-assisted research, mathematics in particular, needs a record that shows who or what did
each step, and when, without publishing unpublished ideas. Disclosure guidance (September 2026)
asks for the models, prompts, time, cost and failed attempts behind a result. Priority disputes
over unpublished work show that a dated, verifiable record of one's own prompts has value.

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

Gaps for this use:
1. Digests are plain SHA-256. A short prompt or reply can be recovered by hashing guesses,
   so a digest is not a safe commitment to low-entropy content.
2. An `artifact.write` record holds the Git commit id. That binds the content only through
   Git's SHA-1 objects, and checking it needs the artifact repository. The record has no
   SHA-256 of the content that an outsider could check on its own.
3. No export bundles chosen records, their Merkle proofs and the matching vault plaintext for
   a third party such as a referee.
4. Only traffic through Cairnward is recorded. Use of a provider's web app is not, and the log
   records the model name the API returned, not proof of which model ran.

## Options
1. Do nothing: research plugins keep their own logs. Cheapest; no tamper evidence for them.
2. Generic core features, research-specific parts in a plugin: keyed or salted commitments for
   digests (salt kept in the vault, revealed with the plaintext); a SHA-256 content digest
   added to `artifact.write` records; a selective-disclosure export. A research plugin,
   outside this repository as ADR-0017 requires, records Lean statements, proof exports and
   checking reports as artifacts.
3. Research features in core: simplest to wire, but breaks ADR-0017.

## Decision
Deferred. If taken up, option 2, because it keeps the core generic and gives every user, not
only researchers, safer digests, checkable artifact records and selective disclosure.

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
