"""All pages are rendered from Markdown through Pelican's PagesGenerator."""
from pathlib import Path
import yaml

BASE = Path(__file__).resolve().parent
def read_yaml(filename):
    return yaml.safe_load((BASE / "data" / filename).read_text(encoding="utf-8"))

EVENT = read_yaml("event.yml")
PROGRAM = read_yaml("program.yml")
COPY = {lang: read_yaml(f"{lang}.yml") for lang in ("en", "id")}
AUTHOR = "Conference organizers"
SITENAME = EVENT["name"]
TIMEZONE = "Asia/Jakarta"
PATH = "content"
THEME = "theme"
OUTPUT_PATH = "dist"
SITEURL = ""
RELATIVE_URLS = False
DEFAULT_LANG = "en"
ARTICLE_PATHS = []
PAGE_PATHS = ["pages"]
STATIC_PATHS = []
THEME_STATIC_PATHS = ["static"]
DIRECT_TEMPLATES = []
PAGINATED_TEMPLATES = {}
FEED_ALL_ATOM = FEED_ATOM = TRANSLATION_FEED_ATOM = None
CATEGORY_FEED_ATOM = AUTHOR_FEED_ATOM = TAG_FEED_ATOM = None
PAGE_SAVE_AS = PAGE_LANG_SAVE_AS = "{slug}.html"
PAGE_URL = PAGE_LANG_URL = "{slug}.html"
JINJA_ENVIRONMENT = {"autoescape": True, "trim_blocks": True, "lstrip_blocks": True}
AUTHOR_FEED_RSS = None

# Keep the proposal system separate from the static files.
import os
from urllib.parse import urlsplit
EVENT["cfp_url"] = os.environ.get("PRETALX_CFP_URL", EVENT["cfp_url"]).strip()
if EVENT["cfp_url"]:
    cfp = urlsplit(EVENT["cfp_url"])
    if (cfp.scheme != "https" or not cfp.hostname or cfp.username is not None
            or cfp.hostname in {"github.com", "www.github.com"} or cfp.query or cfp.fragment):
        raise ValueError("Use the public HTTPS pretalx CfP address without credentials or tokens.")
if not EVENT["show_program"]:
    PROGRAM = []
