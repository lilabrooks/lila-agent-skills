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


def test_catalog_matches_readme_tasks_and_skill_packages() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    inventory = readme.split("## Skill inventory\n")[1].split("\n## ")[0]
    headings = re.split(r"^### (.+)$", inventory, flags=re.MULTILINE)
    expected = [
        (heading, re.findall(r"^\| `([^`]+)` \|", section, re.MULTILINE))
        for heading, section in zip(headings[1::2], headings[2::2], strict=True)
    ]
    assert all(names for _, names in expected)
    assert sorted(name for _, names in expected for name in names) == skill_names()

    html = SITE_INDEX.read_text(encoding="utf-8")
    sections = re.split(r'<h3 class="task-heading" id="[^"]+">([^<]+)</h3>', html)
    actual = []
    for heading, section in zip(sections[1::2], sections[2::2], strict=True):
        names = []
        for card in re.findall(
            r'<article class="compact-card catalog-card skill-card">(.*?)</article>',
            section,
            re.DOTALL,
        ):
            title = re.search(r"<h4[^>]*><code>([^<]+)</code></h4>", card)
            assert title
            name = title[1]
            assert f'href="{REPOSITORY_URL}/blob/main/skills/{name}/SKILL.md"' in card
            names.append(name)
        actual.append((heading, names))
    assert actual == expected
    assert html.count("/SKILL.md") == len(skill_names())


def test_category_links_match_unique_task_headings() -> None:
    html = SITE_INDEX.read_text(encoding="utf-8")
    nav = re.search(r'<nav class="category-links"[^>]*>(.*?)</nav>', html, re.DOTALL)
    assert nav
    links = re.findall(r'<a href="#([^"]+)">([^<]+)</a>', nav[1])
    headings = re.findall(r'<h3 class="task-heading" id="([^"]+)">([^<]+)</h3>', html)
    assert links and links == headings
    for target, _ in links:
        assert html.count(f'id="{target}"') == 1


def test_catalog_links_to_live_release_and_install_examples() -> None:
    html = SITE_INDEX.read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert f'href="{REPOSITORY_URL}/releases/latest"' in html
    assert "/releases/tag/" not in html
    for host in ("codex", "claude"):
        command = f"sh scripts/link-skill.sh {host} github-publish-changes"
        assert command in readme and command in html


@pytest.mark.parametrize("source", ["page", "description", "og:description"])
def test_catalog_copy_avoids_fixed_totals(catalog: CatalogParser, source: str) -> None:
    text = " ".join(catalog.text) if source == "page" else catalog.descriptions[source]
    assert text.strip()
    assert not re.search(r"\b\d+\s+(?:agent\s+)?skills\b", text, re.IGNORECASE)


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


def test_catalog_and_readme_link_to_packaged_replay_guide() -> None:
    guide = "skills/first-use-test/references/replays.md"
    assert (ROOT / guide).is_file()
    html = SITE_INDEX.read_text(encoding="utf-8")
    assert f'href="{REPOSITORY_URL}/blob/main/{guide}"' in html
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    inventory, usage = readme.split("## Agent compatibility\n")
    assert f"]({guide})" in inventory
    assert f"]({guide})" in usage
