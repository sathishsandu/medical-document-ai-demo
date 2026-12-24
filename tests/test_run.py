"""The whole command, with a stand-in for Claude that replies from the answer key."""

import json
import shutil
from pathlib import Path
from types import SimpleNamespace

import anthropic
import pytest

from medextract import __main__ as cli

CASES = Path(__file__).resolve().parent.parent / "cases"


class KeyClient:
    """Finds the case from its page count and text, then returns its answer key as the reply."""

    def __init__(self):
        self.messages = self

    def create(self, **request):
        texts = " ".join(b["text"] for b in request["messages"][0]["content"] if b["type"] == "text")
        name = "case_01" if "Robin" in texts else "case_02" if "Jordan" in texts else "case_03"
        rows = json.loads((CASES / "answer_key" / f"{name}.json").read_text(encoding="utf-8"))["rows"]
        reply = json.dumps({"rows": [{**row, "legibility_note": None} for row in rows]})
        return SimpleNamespace(model=request["model"], stop_reason="end_turn",
                               content=[SimpleNamespace(type="text", text=reply)],
                               usage=SimpleNamespace(input_tokens=1000, output_tokens=100))


@pytest.fixture
def folders(tmp_path, monkeypatch):
    shutil.copytree(CASES, tmp_path / "cases")
    (tmp_path / "docs").mkdir()
    monkeypatch.setattr(cli, "ROOT", tmp_path)  # so a real .env is not read
    for name, folder in (("CASES", "cases"), ("OUTPUT", "output"), ("DOCS", "docs")):
        monkeypatch.setattr(cli, name, tmp_path / folder)
    return tmp_path


def test_run_all_cases(folders, monkeypatch, capsys):
    monkeypatch.setattr(anthropic, "Anthropic", KeyClient)
    assert cli.run(sorted((folders / "cases").glob("*.pdf")), cli.DEFAULT_MODEL) == 0

    for name, rows in (("case_01", 6), ("case_02", 10), ("case_03", 6)):
        result = json.loads((folders / "output" / f"{name}.json").read_text(encoding="utf-8"))
        assert len(result["records"]) == rows
        assert result["score"]["correct_fields"] == rows * 6
        assert result["usage"]["cost_usd"] == 0.006
    lines = (folders / "output" / "medications.csv").read_text(encoding="utf-8-sig").splitlines()
    assert len(lines) == 23
    assert "SAMPLE" not in capsys.readouterr().out


def test_missing_key_gives_a_clear_message(folders, monkeypatch, capsys):
    class NoCredentials:
        def __init__(self):
            raise anthropic.AnthropicError("no credentials")

    monkeypatch.setattr(anthropic, "Anthropic", NoCredentials)
    assert cli.run([folders / "cases" / "case_01.pdf"], cli.DEFAULT_MODEL) == 1
    assert "ANTHROPIC_API_KEY" in capsys.readouterr().err
    assert not (folders / "output").exists()


def test_missing_file(folders, capsys):
    assert cli.run([folders / "nope.pdf"], cli.DEFAULT_MODEL) == 1
    assert "nope.pdf" in capsys.readouterr().err
