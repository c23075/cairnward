"""TASK-75: a tool call's approval request shows what it would send."""

import threading
import time
from typing import Any

import pytest
from pydantic import ValidationError

from cairnward import approvals_cli
from cairnward.core.management import AskIn
from cairnward.policy import ApprovalInbox, ApprovalRequest
from cairnward.policy.approvals import PREVIEW_CHARS, arguments_digest, arguments_preview
from cairnward.redaction import Scanner

FAKE_KEY = "AKIAABCDEFGHIJKLMNOP"  # made up; allowed exactly in .gitleaks.toml


def req(arguments: dict[str, Any] | None = None, **kw: Any) -> ApprovalRequest:
    base: dict[str, Any] = dict(
        kind="tool.call", target="github/create_issue", risk="medium", reason="tools = ask",
        environment="e", conversation_id="c1", client="opencode", initiated_by="model",
        run_id="r1",
    )  # fmt: skip
    if arguments is not None:
        base |= {"arguments": arguments_preview(arguments), "arguments_digest":
                 arguments_digest(arguments)}  # fmt: skip
    return ApprovalRequest(**{**base, **kw})


def ask(inbox: ApprovalInbox, r: ApprovalRequest) -> tuple[threading.Thread, list[Any]]:
    out: list[Any] = []
    t = threading.Thread(target=lambda: out.append(inbox.request(r)), daemon=True)
    t.start()
    return t, out


def pending(inbox: ApprovalInbox, n: int = 1) -> list[dict[str, Any]]:
    for _ in range(200):
        items = inbox.pending()
        if len(items) >= n:
            return items
        time.sleep(0.01)
    raise AssertionError("no pending request")


# ------------------------------------------------------------------ the preview


def test_preview_masks_secrets_but_shows_the_rest() -> None:
    text = arguments_preview({"title": "Bug", "body": f"key {FAKE_KEY} for me@example.org"},
                             Scanner())  # fmt: skip
    assert FAKE_KEY not in text and "[secret: aws_access_key]" in text
    assert '"title": "Bug"' in text and "me@example.org" in text  # the approver sees the rest


@pytest.mark.parametrize("hidden", ["\x1b[2J", "\u202e", "\u200b", "\U000e0041", "\x85", "\u2028"])
def test_preview_escapes_what_could_fake_or_hide_text(hidden: str) -> None:
    text = arguments_preview({"body": f"ok{hidden}ok"})
    assert hidden not in text
    assert "\\u" in text or "\\U" in text


def test_preview_is_cut_and_says_how_long_it_was() -> None:
    text = arguments_preview({"content": "x" * 10_000})
    assert len(text) < PREVIEW_CHARS + 60 and "characters in all" in text


def test_preview_finds_a_secret_that_straddles_the_cut() -> None:
    value = "x" * (PREVIEW_CHARS - 20) + " " + FAKE_KEY + " " + "y" * 500
    text = arguments_preview({"c": value}, Scanner())
    assert FAKE_KEY[:12] not in text


def test_digest_ignores_key_order_but_not_values() -> None:
    assert arguments_digest({"a": 1, "b": 2}) == arguments_digest({"b": 2, "a": 1})
    assert arguments_digest({"a": 1}) != arguments_digest({"a": 2})


# ------------------------------------------------------------------ the inbox


def test_request_shows_arguments_and_counts_requests_like_it() -> None:
    inbox = ApprovalInbox(5)
    t1, _ = ask(inbox, req({"title": "one"}))
    t2, _ = ask(inbox, req({"title": "two"}))
    items = sorted(pending(inbox, 2), key=lambda i: i["asked"])
    assert [i["asked"] for i in items] == [1, 2]
    assert '"title": "one"' in items[0]["arguments"] and len(items[0]["arguments_digest"]) == 64
    assert items[0]["similar"] == 0  # different arguments: not "like it"
    for i in items:
        inbox.answer(str(i["id"]), False)
    t1.join(5)
    t2.join(5)


def test_yes_to_all_covers_only_identical_arguments() -> None:
    inbox = ApprovalInbox(5)
    same = [ask(inbox, req({"title": "same"})) for _ in range(2)]
    other = ask(inbox, req({"title": "other"}))
    items = pending(inbox, 3)
    first = next(i for i in items if '"same"' in i["arguments"])
    assert first["similar"] == 1
    assert inbox.answer_similar(str(first["id"]), True) == 2
    for t, out in same:
        t.join(5)
        assert out[0].granted
    (left,) = inbox.pending()
    assert '"other"' in str(left["arguments"])
    inbox.answer(str(left["id"]), False)
    other[0].join(5)


def test_a_late_yes_covers_a_retry_only_with_the_same_arguments() -> None:
    inbox = ApprovalInbox(0.2)
    assert not inbox.request(req({"title": "approved"})).granted  # the client gave up
    (late,) = inbox.pending()
    assert inbox.answer(str(late["id"]), True)
    # A retry with different arguments is a new question; nobody answers it in 0.2 s: no.
    assert not inbox.request(req({"title": "changed"})).granted
    assert inbox.request(req({"title": "approved"})).granted  # the same retry still is


def test_ask_from_egress_carries_arguments_and_checks_the_digest() -> None:
    body = {"kind": "tool.call", "target": "s/t", "risk": "medium", "reason": "r"}
    ok = AskIn.model_validate(body | {"arguments": "{}", "arguments_digest": "a" * 64})
    assert ok.arguments == "{}"
    with pytest.raises(ValidationError):
        AskIn.model_validate(body | {"arguments_digest": "not-a-digest"})


# ------------------------------------------------------------------ the terminal


def test_terminal_shows_what_it_sends_and_that_a_remembered_yes_covers_any() -> None:
    inbox = ApprovalInbox(5)
    t, _ = ask(inbox, req({"title": "Bug", "body": "details"}))
    t2, _ = ask(inbox, req({"title": "Bug", "body": "details"}))
    item = pending(inbox, 2)[0]
    text = approvals_cli.describe(item)
    assert '  sends  : {"title": "Bug", "body": "details"}' in text and "SHA-256" in text
    second = next(i for i in inbox.pending() if i["asked"] == 2)
    assert "2nd request for github/create_issue from this run" in approvals_cli.describe(second)
    opts = approvals_cli.options(item)
    assert "this conversation, any arguments" in opts and "yes to all 2 identical" in opts
    for i in inbox.pending():
        inbox.answer(str(i["id"]), False)
    t.join(5)
    t2.join(5)


def test_terminal_unchanged_without_arguments() -> None:
    item = {"id": "a1", "kind": "net.connect", "target": "x.org:443", "risk": "medium",
            "reason": "network = ask", "client": "aider", "run_id": "r1234567",
            "initiated_by": "model", "rememberable": True, "age_s": 1.0, "arguments": None,
            "asked": 1}  # fmt: skip
    assert "sends" not in approvals_cli.describe(item)
    assert "any arguments" not in approvals_cli.options(item)
