from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site" / "index.html"


class SiteParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.hrefs: list[str] = []
        self.title_depth = 0
        self.title_text: list[str] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        element_id = values.get("id")
        if element_id:
            if element_id in self.ids:
                self.errors.append(f"duplicate id: {element_id}")
            self.ids.add(element_id)
        href = values.get("href")
        if href:
            self.hrefs.append(href)
        if tag == "title":
            self.title_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title" and self.title_depth:
            self.title_depth -= 1

    def handle_data(self, data: str) -> None:
        if self.title_depth:
            self.title_text.append(data)


def test_public_site_is_parseable_and_has_unique_ids() -> None:
    parser = SiteParser()
    parser.feed(SITE.read_text(encoding="utf-8"))
    parser.close()
    assert parser.title_text and "HYDRA" in "".join(parser.title_text)
    assert not parser.errors


def test_public_site_preserves_existing_base_token_identity() -> None:
    html = SITE.read_text(encoding="utf-8")
    assert "0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91" in html
    assert "Base Mainnet" in html
    assert "Chain ID 8453" in html
    assert "No replacement token" in html


def test_public_site_discloses_booty_bucks_separation_and_market_risk() -> None:
    html = SITE.read_text(encoding="utf-8")
    assert "Booty Bucks Bank" in html
    assert "not cash" in html
    assert "onchain $B00TYBUCKS" in html
    assert "No one is promised" in html
    assert "not an offer to sell" in html


def test_partner_program_links_are_present() -> None:
    parser = SiteParser()
    parser.feed(SITE.read_text(encoding="utf-8"))
    required = (
        "docs/bootyverse-affiliate-program.md",
        "docs/bootyverse-marketplace-roadmap.md",
        "docs/hydra-investor-diligence-checklist.md",
        "docs/production-readiness-master-checklist.md",
    )
    for path in required:
        assert any(path in href for href in parser.hrefs), f"missing public link: {path}"
