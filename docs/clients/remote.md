# Using Cairnward from another device

Status: **unsupported and not tried on a real phone or second machine.** Remote access is a
non-goal (spec §1.2). This page describes a way that should work with the code as it is, and
what not to do instead. TASK-77 is to try it for real.

Cairnward listens only on `127.0.0.1` and refuses any other address in its configuration. The
model endpoint and the dashboard answer `421` to a request whose `Host` header isn't
`127.0.0.1`, `localhost` or `::1` (a defence against DNS rebinding, spec §3.1 and §4.1). An SSH
tunnel passes both: the other device talks to its own loopback, and the request reaches
Cairnward from the home machine's loopback. Nothing in Cairnward changes.

## From a laptop

1. On the home machine, with `cairnward serve` running, create a key for the device:
```bash
uv run cairnward client add laptop
```
   Its requests are audited under `laptop` and follow that client's policy.
2. On the laptop, open the tunnel. Keep the **same port numbers** on both ends: the dashboard
   accepts an `Origin` only of `http://127.0.0.1:<its own port>`.
```bash
ssh -N -L 8484:127.0.0.1:8484 -L 8485:127.0.0.1:8485 you@home-machine
```
3. Point the chat app or agent at `http://127.0.0.1:8484/v1` with the key, and pick a
   `cw/<environment>:<effort>` model. MCP clients use `http://127.0.0.1:8484/mcp/<environment>`
   ([MCP](mcp.md)).
4. Approvals: in an SSH session run `uv run cairnward approvals`, or run
   `uv run cairnward dashboard --no-open` and open the printed link in the laptop's browser. The
   link works once and for 2 minutes.

## From a phone

The same, with three additions:
- **Reach the home machine** without opening a port on the router, for example with Tailscale or
  WireGuard, and use SSH over that.
- **Open the tunnel** with an SSH app that forwards ports: Termux on Android (the `ssh -L`
  command above) or an iOS SSH client with port forwarding. The tunnel lasts only while the app
  keeps it open.
- **Use a chat app** that takes a custom OpenAI-compatible base URL, set to
  `http://127.0.0.1:8484/v1` with its own key (`cairnward client add phone`).

## What not to do

- **Tailscale Serve or Funnel, or a reverse proxy** (Caddy, nginx). They send the machine's name
  as `Host`, so requests get `421`. Rewriting the header to get past that removes the
  DNS-rebinding defence and puts an endpoint with no TLS, protected only by an API key, on the
  network. The dashboard isn't hardened for that, and loopback-only binding is deliberately not
  switchable (spec §5.0).
- **Ollama, or another model server, straight over the network.** That bypasses Cairnward: no
  policy, redaction or audit.

## Caveats

- Whoever holds your SSH key can do anything you can on the home machine, including answering
  approvals. Use a key with a passphrase, and on a phone, the phone's own lock.
- Desktop notifications for approvals appear on the home machine, not the device.
- The device's chat app may keep its own history, outside Cairnward's vault. Set it to minimal
  or temporary history, as the client guides recommend (for example
  [Open WebUI](open-webui.md)).
- The client on the device isn't sandboxed by Cairnward; only its model and MCP calls are
  controlled and recorded.
