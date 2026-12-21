"""Validate the Pelican build and its single-track editable program."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import os
import argparse
import re
import sys
import yaml

root = Path(__file__).resolve().parents[1]
out = root / "dist"
errors = []


def check(condition, message):
    if not condition:
        errors.append(message)


def read(name):
    return yaml.safe_load((root / "data" / (name + ".yml")).read_text(encoding="utf-8"))


class Page(HTMLParser):
    def __init__(self, filename):
        super().__init__()
        self.ids, self.urls, self.sessions, self.buttons = set(), [], [], []
        self.lang = None
        self.noindex = False
        self.feed(filename.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        if tag == "html":
            self.lang = info.get("lang")
        if tag == "meta" and info.get("name") == "robots":
            self.noindex = "noindex" in info.get("content", "")
        if "id" in info:
            check(info["id"] not in self.ids, f"Duplicate ID {info['id']}")
            self.ids.add(info["id"])
        if "data-key" in info:
            self.sessions.append(info["data-key"])
        if "data-open" in info:
            self.buttons.append(info["data-open"])
        for attr in ("href", "src"):
            if attr in info:
                self.urls.append(info[attr])


def validate(release):
    event, agenda = read("event"), read("program")
    slots = set()
    end = ""
    for row in agenda:
        key = row["key"]
        check(key not in slots, f"Duplicate key {key}")
        slots.add(key)
        check(row['kind'] in ('talk', 'community', 'break'), f"Unknown format for {key}")
        for field in ('start', 'end'):
            check(re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", row[field]), f"Bad time in {key}")
        check(end <= row["start"] < row["end"], f"Overlap or invalid times in {key}")
        end = row["end"]
        for language in ("en", "id"):
            check(len(row[language]) == 2 and all(row[language]), f"Missing translation in {key}")
        if row.get("speaker"):
            check(row["speaker"] in event["speakers"], f"Unknown speaker in {key}")
    check(read("en").keys() == read("id").keys(), "Translation keys differ")
    pages = {p.name: Page(p) for p in out.glob("*.html")}
    expected = {"index.html": "en", "id.html": "id", "code-of-conduct.html": "en", "kode-etik.html": "id"}
    check(set(pages) == set(expected), "Unexpected or missing page")
    for name, page in pages.items():
        check(page.lang == expected.get(name), f"Wrong language in {name}")
        check(event["draft"] == page.noindex, f"Indexing flag in {name}")
        if name in ("index.html", "id.html"):
            body = (out / name).read_text(encoding="utf-8")
            if event["show_program"]:
                check(page.sessions == [s["key"] for s in agenda], f"Stale agenda in {name}")
            else:
                check(not page.sessions and "program" not in page.ids and "proposal" in page.ids, f"CFP mode failed in {name}")
                check(not any(s[page.lang][0] in body for s in agenda), "Unpublished agenda found")
            cfp = os.environ.get("PRETALX_CFP_URL", event["cfp_url"]).strip()
            expected_formats = ["Lightning Talk", "Short Talk", "Regular Talk"]
            check([f[0] for f in read(page.lang)["formats"]] == expected_formats, "Wrong talk formats")
            if not event["show_program"] or cfp:
                cards = body.partition('<div class="formats">')[2].partition('<div id="proposal"')[0]
                check(re.findall(r"<h3>(.*?)</h3>", cards) == expected_formats, f"Wrong format cards in {name}")
                check(re.findall(r"<option>(.*?)</option>", body) == expected_formats, f"Wrong proposal choices in {name}")
            if cfp:
                check(cfp in page.urls, "Missing pretalx link")
        for ident in page.buttons:
            check(ident in page.ids, f"Missing dialog {ident}")
        for url in page.urls:
            link = urlsplit(url)
            if link.scheme:
                check(link.scheme in ("https", "mailto"), f"Unexpected URL scheme in {name}: {url}")
                continue
            target = link.path or name
            check(bool(url) and not link.netloc and (out / target).is_file(), f"Broken link in {name}: {url}")
            if link.fragment:
                check(target in pages and link.fragment in pages[target].ids, f"Missing anchor {url}")
    for file in re.findall(r"url\(([^)]+)\)", (out / "theme/site.css").read_text()):
        check((out / "theme" / file).is_file(), f"Missing asset {file}")
    if release:
        check(not event["draft"], "The site still has draft status.")
        if "pycon" in event["name"].lower():
            check(event["name_approved"], "Confirm permission to use the proposed PyCon name.")
        for field in ("contact_email", "conduct_email", "conduct_team", "organizer"):
            check(event[field], f"Unconfirmed field: {field}")
        for field in ("date", "venue"):
            check(all(event[field][code] for code in ("en","id")), f"Unconfirmed field: {field}")
        check(event["speakers"] or event["cfp_url"] or os.getenv("PRETALX_CFP_URL"), "Provide a program with confirmed speakers or a live CFP.")
    if errors:
        sys.exit("\n".join(errors))
    print(f"Validated {len(pages)} pages, {len(agenda)} source agenda entries, language pairs, times, links, dialogs, fonts and assets.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--release", action="store_true", help="Also check the organizer's publication checklist.")
    validate(parser.parse_args().release)
