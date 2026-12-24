"""The Claude call, tested with a stand-in client. No network and no cost."""

import json
from types import SimpleNamespace

import pytest

from medextract.extractor import ExtractionError, extract
from medextract.pdf_pages import Page
from medextract.pricing import cost_usd

GOOD = json.dumps({"rows": [{"medication": "Aspirin", "dose": "81 mg", "frequency": "daily", "start_date": None,
                             "prescriber": None, "page": 1, "status": "active", "evidence": "Aspirin 81 mg daily",
                             "legibility_note": None}]})


class FakeClient:
    def __init__(self, *replies):
        self.replies = list(replies)
        self.requests = []
        self.messages = self

    def create(self, **request):
        self.requests.append(request)
        stop_reason, text = self.replies.pop(0)
        return SimpleNamespace(
            model=request["model"], stop_reason=stop_reason,
            content=[SimpleNamespace(type="thinking"), SimpleNamespace(type="text", text=text)],
            usage=SimpleNamespace(input_tokens=1000, output_tokens=200),
        )


PAGES = [Page(1, "Aspirin 81 mg daily", b"jpg"), Page(2, "", b"jpg")]


def test_rows_and_request():
    client = FakeClient(("end_turn", GOOD))
    result = extract(client, PAGES, "claude-opus-5-6")
    assert result.rows[0].medication == "Aspirin"
    assert (result.input_tokens, result.output_tokens, result.attempts) == (1000, 200, 1)

    content = client.requests[0]["messages"][0]["content"]
    texts = [block["text"] for block in content if block["type"] == "text"]
    assert "PAGE 1 of 2" in texts and "PAGE 2 of 2" in texts
    assert sum(block["type"] == "image" for block in content) == 2
    assert sum("<text_layer>" in text for text in texts) == 1  # the scan has none


@pytest.mark.parametrize("bad", [("schema_enforcement_failed", ""), ("max_tokens", '{"rows": ['), ("end_turn", "{}")])
def test_unusable_reply_is_retried_and_both_tries_are_counted(bad):
    result = extract(FakeClient(bad, ("end_turn", GOOD)), PAGES)
    assert (result.input_tokens, result.output_tokens, result.attempts) == (2000, 400, 2)


def test_two_unusable_replies_fail():
    with pytest.raises(ExtractionError, match="max_tokens"):
        extract(FakeClient(("max_tokens", ""), ("max_tokens", "")), PAGES)


def test_refusal_is_not_retried():
    client = FakeClient(("refusal", ""))
    with pytest.raises(ExtractionError, match="refusal"):
        extract(client, PAGES)


def test_cost():
    assert cost_usd("claude-opus-5-6", 1_000_000, 1_000_000) == 24.0
    assert cost_usd("claude-opus-5-6", 5000, 1000) == 0.04
    assert cost_usd("some-other-model", 1, 1) is None
