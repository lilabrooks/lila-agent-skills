from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

import pytest

ROOT = Path(__file__).resolve().parents[1]
SITE_ROOT = ROOT / "docs"
SITE_INDEX = SITE_ROOT / "index.html"
REPOSITORY_URL = "https://github.com/lilabrooks/lila-agent-skills"
NUMBER_WORDS = {
    4: "Four",
    5: "Five",
    6: "Six",
    7: "Seven",
    8: "Eight",
    9: "Nine",
    10: "Ten",
    11: "Eleven",
    12: "Twelve",
    13: "Thirteen",
}
STATED_COUNT = re.compile(
    rf"\b(\d+|{'|'.join(NUMBER_WORDS.values())})\s+(?:agent\s+)?skills\b",
    re.IGNORECASE,
)


def skill_names() -> list[str]:
    return sorted(
        path.name
        for path in (ROOT / "skills").iterdir()
        if path.is_dir() and not path.name.startswith(".")
    )


class CatalogParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.local_assets: set[str] = set()
        self.descriptions: dict[str, str] = {}
        self.text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag == "meta":
            name = attributes.get("name") or attributes.get("property")
            if name in ("description", "og:description"):
                self.descriptions[name] = attributes.get("content") or ""
        value = attributes.get("href") if tag in {"a", "link"} else None
        if tag == "script":
            value = attributes.get("src")
        if value and value.startswith("./"):
            self.local_assets.add(value)

    def handle_data(self, data: str) -> None:
        if self.lasttag not in {"title", "script", "style"}:
            self.text.append(data)


@pytest.fixture
def catalog() -> CatalogParser:
    parser = CatalogParser()
    parser.feed(SITE_INDEX.read_text(encoding="utf-8"))
    parser.close()
    return parser


def test_catalog_links_every_skill_package_once() -> None:
    html = SITE_INDEX.read_text(encoding="utf-8")
    names = skill_names()

    assert html.count('class="compact-card catalog-card skill-card"') == len(names)
    for skill_name in names:
        source_url = f"{REPOSITORY_URL}/blob/main/skills/{skill_name}/SKILL.md"
        assert html.count(source_url) == 1


@pytest.mark.parametrize("source", ["page", "description", "og:description"])
def test_every_stated_skill_count_matches_the_inventory(
    catalog: CatalogParser, source: str
) -> None:
    text = " ".join(catalog.text) if source == "page" else catalog.descriptions[source]
    total = len(skill_names())
    word = NUMBER_WORDS.get(total)
    assert word is not None, (
        f"the site spells counts as words; add {total} to NUMBER_WORDS "
        "or switch the site copy to numerals"
    )
    expected = {str(total), word.casefold()}

    stated = {count.casefold() for count in STATED_COUNT.findall(text)}
    assert stated, f"no skill count in {source}"
    assert stated <= expected, f"stale skill counts in {source}: {stated - expected}"


def test_catalog_local_assets_exist(catalog: CatalogParser) -> None:
    assert catalog.local_assets
    for asset in catalog.local_assets:
        path = urlsplit(asset).path
        target = SITE_ROOT / ("index.html" if path == "./" else path.removeprefix("./"))
        assert target.is_file(), f"missing local site asset: {asset}"


def test_catalog_keeps_detailed_guidance_in_canonical_docs() -> None:
    html = SITE_INDEX.read_text(encoding="utf-8")

    assert f"{REPOSITORY_URL}/blob/main/README.md#install-a-skill" in html
    assert f"{REPOSITORY_URL}/blob/main/README.md#agent-compatibility" in html
    assert 'href="./theme/LICENSE"' in html
