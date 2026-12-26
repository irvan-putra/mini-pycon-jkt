"""Tests for scripts/check.py, the site's content checker.

The checker is the only code in the repository, so it is what the coverage gate
measures. These tests cover the parts that can be exercised without a built
site; the rest is what the gate stays red about until it is covered too.
"""

import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("check", ROOT / "scripts" / "check.py")
check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check)


@pytest.fixture(autouse=True)
def fresh_errors(monkeypatch):
    monkeypatch.setattr(check, "errors", [])


def test_check_records_a_failure():
    check.check(True, "fine")
    assert check.errors == []
    check.check(False, "broken")
    assert check.errors == ["broken"]


def test_page_reads_language_indexing_and_links(tmp_path):
    page = tmp_path / "index.html"
    page.write_text(
        '<html lang="en"><head><meta name="robots" content="noindex"></head>'
        '<body><a id="proposal" href="#proposal">x</a>'
        '<a href="https://example.org">y</a>'
        '<button data-open="dialog">z</button>'
        '<div id="dialog"></div></body></html>',
        encoding="utf-8",
    )
    parsed = check.Page(page)
    assert parsed.lang == "en"
    assert parsed.noindex is True
    assert parsed.ids == {"proposal", "dialog"}
    assert parsed.buttons == ["dialog"]
    assert "#proposal" in parsed.urls
    assert "https://example.org" in parsed.urls


def test_page_reports_a_duplicate_id(tmp_path):
    page = tmp_path / "index.html"
    page.write_text('<html><body><div id="a"></div><div id="a"></div></body></html>', encoding="utf-8")
    check.Page(page)
    assert any("Duplicate ID a" in message for message in check.errors)


def test_read_loads_a_data_file(tmp_path, monkeypatch):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "event.yml").write_text("name: Mini PyCon\ndraft: true\n", encoding="utf-8")
    monkeypatch.setattr(check, "root", tmp_path)
    assert check.read("event") == {"name": "Mini PyCon", "draft": True}
