# Threat model review, 2026-12-03 (NFR-S2)

The owner asked whether the threat model covers the agent running under Cairnward, and outside
attackers who may themselves be agents. It did, threat by threat, but named no adversaries, and
pictured the agent as steered rather than working against the owner on purpose.

No component, data flow or trust boundary changed. This review adds structure and four threats.

**How it was reviewed:**
- Each of T-01 to T-40 was assigned to the adversary it comes from; each adversary has at least
  one threat.
- The controls cited for T-41 to T-44 were checked against the spec (§4.2, §5.2 to §5.4):
  approvals (D46, D54), anchoring with a deploy key and a separate signing key (D49), redaction,
  and tool pinning.
- Context: AI penetration-testing agents are in use by attackers (Talos and Microsoft report
  ARTEX used to find exposed credentials and reach cloud secrets within minutes).
- The reviewer is the coding assistant, so an outside review is still outstanding (TASK-9), and
  no adversarial agent has run against Cairnward yet (TASK-71).

## What changed in the model
- **New section, Adversaries:** the agent under Cairnward, content authors, tool and server
  authors, the supply chain, local programs and people, someone holding the disk, and outsiders.
  Any may be an agent: faster, persistent and adaptive.
- **New threats:**
  - **T-41:** an agent probing for a way out over many attempts.
  - **T-42:** approval fatigue.
  - **T-43:** outside agents finding exposed credentials at machine speed.
  - **T-44:** adaptive injection from sites, servers or other parties' agents.
- Version 0.9.

## Findings
- Nothing flags a run whose requests keep being refused (T-41), and approval requests have no
  limit per run (T-42): TASK-73.
- A tool call's approval request doesn't show the call's arguments (found in `mcp/hub.py`), so the
  owner approves `github/create_issue` without seeing the issue text (T-42): TASK-75.
- Secrets an agent writes into workspace files aren't scanned before the owner pushes them, and
  a stolen deploy key can delete anchors, though not forge them (T-43): TASK-74.
