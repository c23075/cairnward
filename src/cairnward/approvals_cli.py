"""`cairnward approvals`: answer what Cairnward is waiting to ask you (spec §5.3, M2).

Talks to the running core's inbox over the management socket. In watch mode (the
default) it waits for requests, shows each one and reads the answer:
  y  yes (a connection from a run: for the rest of that run; otherwise this once)
  c  yes, for this conversation        e  yes, for this environment
  n  no (also what happens when nobody answers in time)
High-risk and user-only requests can't be remembered: only y or n.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from typing import Any, TextIO

import httpx

ANSWERS = {"y": (True, "once"), "c": (True, "conversation"), "e": (True, "environment"),
           "n": (False, "once")}  # fmt: skip


def describe(item: dict[str, Any]) -> str:
    where = [f"environment {item['environment']}" if item.get("environment") else "",
             f"client {item['client']}" if item.get("client") else "",
             f"run {str(item['run_id'])[:8]}" if item.get("run_id") else "",
             f"started by {item['initiated_by']}"]  # fmt: skip
    state = "the client gave up waiting; yes applies to its retry" if item.get("gave_up") else (
        f"waiting {item['age_s']:.0f}s")  # fmt: skip
    lines = [
        f"[{item['id']}] {item['risk']} risk, {state}",
        f"  action : {item['kind']}",
        f"  target : {item['target']}",
        f"  why    : {item['reason']}",
        f"  where  : {', '.join(w for w in where if w)}",
    ]
    if item.get("arguments") is not None:
        lines.append(f"  sends  : {item['arguments']}")
        if item.get("arguments_digest"):
            lines.append(f"           (SHA-256 {str(item['arguments_digest'])[:16]}…)")
    if int(item.get("asked") or 1) > 1:
        who = "run" if item.get("run_id") else "client"
        lines.append(f"  asked  : {_ordinal(int(item['asked']))} request for {item['target']} "
                     f"from this {who}")  # fmt: skip
    if item.get("provenance"):
        lines.append(
            "  NOTE   : untrusted content entered the conversation since your last message:"
        )
        lines += [f"           - {p}" for p in item["provenance"]]
    return "\n".join(lines)


def _ordinal(n: int) -> str:
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def options(item: dict[str, Any]) -> str:
    yes = "this run" if item.get("run_id") and item["kind"] == "net.connect" else "once"
    same = "identical" if item.get("arguments") is not None else "like it"
    extra = f"  [a] yes to all {int(item['similar']) + 1} {same}" if item.get("similar") else ""
    if item.get("rememberable"):
        # A remembered yes covers this tool whatever it is later asked to send: say so.
        any_args = ", any arguments" if item.get("arguments") is not None else ""
        return (f"[y] yes, {yes}  [c] this conversation{any_args}  "
                f"[e] this environment{any_args}{extra}  [n] no")  # fmt: skip
    return f"[y] yes, {yes}{extra}  [n] no"


def parse_answer(reply: str, item: dict[str, Any]) -> tuple[bool, str] | None:
    reply = reply.strip().lower()
    reply = {"yes": "y", "no": "n"}.get(reply, reply)
    if reply == "a":
        return (True, "once") if item.get("similar") else None
    if reply in ("c", "e") and not item.get("rememberable"):
        return None
    if reply == "c" and not item.get("conversation_id"):
        return None
    return ANSWERS.get(reply)


def send(mgmt: httpx.Client, request_id: str, granted: bool, scope: str, *,
         similar: bool = False, secret: str | None = None) -> bool:  # fmt: skip
    body: dict[str, Any] = {"granted": granted, "scope": scope, "similar": similar}
    if secret is not None:
        body["secret"] = secret
    resp = mgmt.post(f"/v1/approvals/{request_id}", json=body)
    return resp.status_code == 200


def ask_passphrase(prompt: str) -> str:
    import getpass

    return getpass.getpass(prompt)


def _notify(item: dict[str, Any]) -> None:
    exe = shutil.which("notify-send")
    if exe:
        subprocess.run(  # noqa: S603 - fixed program, our own text
            [exe, "--app-name=Cairnward", "Cairnward: approval needed",
             f"{item['kind']} {item['target']}"],
            check=False, capture_output=True, timeout=5,
        )  # fmt: skip


def list_pending(mgmt: httpx.Client, out: TextIO, *, as_json: bool) -> int:
    pending = mgmt.get("/v1/approvals").json()["pending"]
    if as_json:
        out.write(json.dumps(pending, indent=2) + "\n")
    elif not pending:
        out.write("nothing waiting for an answer\n")
    else:
        for item in pending:
            out.write(describe(item) + "\n")
    return 0


def watch(mgmt: httpx.Client, stdin: TextIO, out: TextIO, *, notify: bool = True,
          once: bool = False) -> int:  # fmt: skip
    """Answer requests as they arrive. `once`: stop when nothing is pending."""
    version, seen = 0, set[str]()
    out.write("Waiting for approval requests (Ctrl+C to stop)...\n")
    out.flush()
    while True:
        data = mgmt.get("/v1/approvals/wait", params={"version": version, "timeout": 25},
                        timeout=40).json()  # fmt: skip
        version = data["version"]
        pending = data["pending"]
        if once and not pending:
            return 0
        for item in pending:
            if item["id"] in seen:
                continue
            seen.add(item["id"])
            if notify:
                _notify(item)
            out.write("\n" + describe(item) + "\n")
            while True:
                out.write(f"  {options(item)}: ")
                out.flush()
                line = stdin.readline()
                if not line:  # end of input
                    return 0
                answer = parse_answer(line, item)
                if answer is not None:
                    break
                out.write("  (not one of the options)\n")
            secret = None
            if answer[0] and item.get("needs_secret"):
                secret = ask_passphrase("  Passphrase (typed here only, never in the chat): ")
                if len(secret) < 8 or ask_passphrase("  Again: ") != secret:
                    out.write("  -> passphrases differ or are too short: answered no\n")
                    answer, secret = (False, "once"), None
            ok = send(mgmt, item["id"], *answer, similar=line.strip().lower() == "a",
                      secret=secret)  # fmt: skip
            out.write(("  -> " + ("allowed" if answer[0] else "denied")) if ok
                      else "  -> too late: it was answered elsewhere or timed out")  # fmt: skip
            out.write("\n")
            out.flush()
