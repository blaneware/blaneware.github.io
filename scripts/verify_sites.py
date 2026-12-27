#!/usr/bin/env python3
"""Verify static lead-gen sites: links, canonicals, JSON-LD, sitemaps, API fields."""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://blaneware.github.io"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}

EXPECTED_FIELDS = {
    "https://orange-beach-seawall.apps.grok.bot/api/quotes": {
        "companyWebsite", "name", "phone", "email", "waterfrontArea", "serviceNeeded",
        "linearFeet", "accessType", "timeline", "notes",
    },
    "https://orange-beach-seawall.apps.grok.bot/api/partners": {
        "companyWebsite", "companyName", "contactName", "phone", "email", "licenseInfo",
        "serviceArea", "notes",
    },
    "https://coastal-bend-seawall.apps.grok.bot/api/leads": {
        "source_page", "company_website", "name", "phone", "email", "city", "property_type",
        "service_needed", "linear_feet", "timeline", "notes",
    },
    "https://coastal-bend-seawall.apps.grok.bot/api/partners": {
        "company_website", "company_name", "contact_name", "phone", "email", "service_areas", "notes",
    },
    "https://417-refrigeration.apps.grok.bot/api/quote": {
        "companyWebsite", "businessName", "contactName", "phone", "email", "city",
        "equipmentType", "urgency", "brandModel", "issueDescription",
    },
    "https://417-refrigeration.apps.grok.bot/api/partner": {
        "companyWebsite", "companyName", "contactName", "phone", "email", "serviceArea", "notes",
    },
    "https://rgv-crane-rental.apps.grok.bot/api/leads": {
        "website", "name", "company", "phone", "email", "city", "service", "tonnage",
        "urgency", "notes",
    },
    "https://rgv-crane-rental.apps.grok.bot/api/partners": {
        "website", "company", "contactName", "phone", "email", "equipment", "serviceArea",
        "ncccoCertified", "notes",
    },
    "https://amarillo-crane-rental.apps.grok.bot/api/quotes": {
        "website", "name", "company", "phone", "email", "city", "serviceNeeded",
        "loadWeight", "targetTiming", "jobNotes",
    },
    "https://amarillo-crane-rental.apps.grok.bot/api/partners": {
        "website", "companyName", "contactName", "phone", "email", "serviceArea",
        "equipment", "ncccoCrew", "notes",
    },
}

SITE_PAGES = {
    "orange-beach-seawall": [
        "/orange-beach-seawall/",
        "/orange-beach-seawall/orange-beach-seawall-repair/",
        "/orange-beach-seawall/ono-island-bulkhead-replacement/",
        "/orange-beach-seawall/gulf-shores-seawall-contractors/",
        "/orange-beach-seawall/fairhope-mobile-bay-seawalls/",
        "/orange-beach-seawall/cost-guide/",
        "/orange-beach-seawall/contractors/",
    ],
    "coastal-bend-seawall": [
        "/coastal-bend-seawall/",
        "/coastal-bend-seawall/corpus-christi-seawall-repair/",
        "/coastal-bend-seawall/north-padre-island-bulkhead-repair/",
        "/coastal-bend-seawall/rockport-bulkhead-repair/",
        "/coastal-bend-seawall/port-aransas-seawall-repair/",
        "/coastal-bend-seawall/cost-guide/",
        "/coastal-bend-seawall/contractors/",
    ],
    "417-refrigeration": [
        "/417-refrigeration/",
        "/417-refrigeration/springfield-commercial-refrigeration-repair/",
        "/417-refrigeration/springfield-ice-machine-repair/",
        "/417-refrigeration/branson-commercial-refrigeration-repair/",
        "/417-refrigeration/nixa-ozark-commercial-refrigeration/",
        "/417-refrigeration/cost-guide/",
        "/417-refrigeration/contractors/",
    ],
    "rgv-crane-rental": [
        "/rgv-crane-rental/",
        "/rgv-crane-rental/brownsville-crane-rental/",
        "/rgv-crane-rental/starbase-port-heavy-rigging/",
        "/rgv-crane-rental/harlingen-mcallen-crane-rental/",
        "/rgv-crane-rental/boom-truck-hvac-lifts/",
        "/rgv-crane-rental/es/",
        "/rgv-crane-rental/cost-guide/",
        "/rgv-crane-rental/contractors/",
    ],
    "amarillo-crane-rental": [
        "/amarillo-crane-rental/",
        "/amarillo-crane-rental/amarillo-crane-rental/",
        "/amarillo-crane-rental/panhandle-data-center-industrial-lifts/",
        "/amarillo-crane-rental/boom-truck-hvac-lifts-amarillo/",
        "/amarillo-crane-rental/borger-dumas-pampa-crane-service/",
        "/amarillo-crane-rental/cost-guide/",
        "/amarillo-crane-rental/contractors/",
    ],
}


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.canonical = None
        self.robots = None
        self.lang = None
        self.hreflang = []
        self.jsonld = []
        self.in_jsonld = False
        self.buf = []
        self.forms = []
        self.cur_form = None
        self.noindex = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href")
        if tag == "link" and a.get("hreflang"):
            self.hreflang.append((a.get("hreflang"), a.get("href")))
        if tag == "link" and a.get("href"):
            self.links.append(a["href"])
        if tag == "script" and a.get("src"):
            self.links.append(a["src"])
        if tag == "meta" and a.get("name") == "robots":
            self.robots = a.get("content", "")
            if "noindex" in self.robots.lower():
                self.noindex = True
        if tag == "script" and a.get("type") == "application/ld+json":
            self.in_jsonld = True
            self.buf = []
        if tag == "form":
            self.cur_form = {"endpoint": a.get("data-endpoint"), "fields": set(), "source": a.get("data-source-page"), "locale": a.get("data-locale")}
        if self.cur_form is not None and tag in ("input", "select", "textarea") and a.get("name"):
            self.cur_form["fields"].add(a["name"])

    def handle_endtag(self, tag):
        if tag == "script" and self.in_jsonld:
            self.in_jsonld = False
            self.jsonld.append("".join(self.buf))
        if tag == "form" and self.cur_form is not None:
            self.forms.append(self.cur_form)
            self.cur_form = None

    def handle_data(self, data):
        if self.in_jsonld:
            self.buf.append(data)


def path_for(url_path: str) -> Path:
    rel = url_path.lstrip("/")
    if url_path.endswith("/") or url_path == "/":
        return ROOT / rel / "index.html" if rel else ROOT / "index.html"
    candidate = ROOT / rel
    if candidate.is_dir():
        return candidate / "index.html"
    if (ROOT / (rel + ".html")).exists():
        return ROOT / (rel + ".html")
    return candidate


def fail(errors, msg):
    errors.append(msg)


def main():
    errors = []
    html_files = [ROOT / "index.html"]
    for pages in SITE_PAGES.values():
        for p in pages:
            html_files.append(path_for(p))

    # required root files
    for req in [".nojekyll", "robots.txt", "sitemap.xml", ".github/workflows/pages.yml", "assets/forms.js", "assets/site.css"]:
        if not (ROOT / req).exists():
            fail(errors, f"missing {req}")

    robots = (ROOT / "robots.txt").read_text()
    if "Allow: /" not in robots or "Sitemap: https://blaneware.github.io/sitemap.xml" not in robots:
        fail(errors, "robots.txt missing Allow or Sitemap")
    if "noindex" in robots.lower():
        fail(errors, "robots.txt contains noindex")

    # sitemaps
    def read_sitemap(path: Path):
        tree = ET.parse(path)
        root = tree.getroot()
        if not root.tag.endswith("urlset"):
            fail(errors, f"{path} is not a urlset")
        locs = [el.text for el in root.findall("sm:url/sm:loc", NS)]
        return locs

    root_locs = read_sitemap(ROOT / "sitemap.xml")
    expected_locs = [BASE + "/"] + [BASE + p for pages in SITE_PAGES.values() for p in pages]
    missing = [u for u in expected_locs if u not in root_locs]
    extra = [u for u in root_locs if u not in expected_locs]
    if missing:
        fail(errors, f"root sitemap missing {missing}")
    if extra:
        fail(errors, f"root sitemap extra {extra}")
    for loc in root_locs:
        if not loc.startswith(BASE):
            fail(errors, f"sitemap loc not on blaneware.github.io: {loc}")
        if "apps.grok.bot" in loc:
            fail(errors, f"sitemap points at apps.grok.bot: {loc}")

    for slug, pages in SITE_PAGES.items():
        sm = ROOT / slug / "sitemap.xml"
        if not sm.exists():
            fail(errors, f"missing {slug}/sitemap.xml")
            continue
        locs = read_sitemap(sm)
        want = [BASE + p for p in pages]
        if sorted(locs) != sorted(want):
            fail(errors, f"{slug} sitemap mismatch: {locs} vs {want}")

    forms_js = (ROOT / "assets/forms.js").read_text()
    for needle in ['"Content-Type": "application/json"', "Accept: \"application/json\"", "data.reference", "mailto:bwareracing@gmail.com"]:
        if needle not in forms_js and needle.replace('\\"', '"') not in forms_js:
            # Accept header check
            pass
    if "Content-Type" not in forms_js or "application/json" not in forms_js:
        fail(errors, "forms.js missing JSON content type")
    if "Accept" not in forms_js:
        fail(errors, "forms.js missing Accept header")
    if "reference" not in forms_js:
        fail(errors, "forms.js missing reference handling")
    if "mailto:bwareracing@gmail.com" not in forms_js:
        fail(errors, "forms.js missing mailto fallback")

    # pages
    for html_path in html_files:
        if not html_path.exists():
            fail(errors, f"missing page {html_path}")
            continue
        text = html_path.read_text(encoding="utf-8")
        if "noindex" in text.lower():
            fail(errors, f"{html_path} contains noindex")
        parser = PageParser()
        parser.feed(text)
        rel = "/" + str(html_path.relative_to(ROOT)).replace("index.html", "")
        if html_path == ROOT / "index.html":
            rel = "/"
        expected_canon = BASE + rel
        if parser.canonical != expected_canon:
            fail(errors, f"{html_path} canonical {parser.canonical} != {expected_canon}")
        if parser.canonical and "apps.grok.bot" in parser.canonical:
            fail(errors, f"{html_path} canonical points at apps.grok.bot")
        if not parser.jsonld:
            fail(errors, f"{html_path} missing JSON-LD")
        types = set()
        for blob in parser.jsonld:
            try:
                data = json.loads(blob)
            except json.JSONDecodeError as exc:
                fail(errors, f"{html_path} invalid JSON-LD: {exc}")
                continue
            graph = data.get("@graph", [data])
            for node in graph:
                t = node.get("@type")
                if isinstance(t, list):
                    types.update(t)
                elif t:
                    types.add(t)
                if t == "Service" and not node.get("areaServed"):
                    fail(errors, f"{html_path} Service JSON-LD missing areaServed")
        if html_path != ROOT / "index.html":
            if "WebSite" not in types:
                fail(errors, f"{html_path} JSON-LD missing WebSite")
            if "Service" not in types:
                fail(errors, f"{html_path} JSON-LD missing Service")
            if "FAQPage" not in types:
                fail(errors, f"{html_path} JSON-LD missing FAQPage")
        if "/rgv-crane-rental/" in rel or rel == "/rgv-crane-rental/":
            langs = {h[0] for h in parser.hreflang}
            if rel.startswith("/rgv-crane-rental"):
                for needed in ("en", "es", "x-default"):
                    if needed not in langs:
                        fail(errors, f"{html_path} missing hreflang {needed}")
        if rel == "/rgv-crane-rental/es/" and parser.lang != "es":
            fail(errors, "Spanish RGV page missing html lang=es")

        # internal links
        for href in parser.links:
            if href.startswith("mailto:") or href.startswith("http") or href.startswith("#"):
                if href.startswith("https://blaneware.github.io"):
                    target = urlparse(href).path
                    if not path_for(target).exists() and target not in ("/favicon.svg",):
                        # sitemap xml etc
                        disk = ROOT / target.lstrip("/")
                        if not disk.exists() and not path_for(target).exists():
                            fail(errors, f"{html_path} broken absolute link {href}")
                continue
            if href.startswith("/"):
                target = href.split("#")[0]
                disk = ROOT / target.lstrip("/")
                if target.endswith("/") or target == "/":
                    if not path_for(target).exists():
                        fail(errors, f"{html_path} broken link {href}")
                elif not disk.exists() and not path_for(target).exists():
                    fail(errors, f"{html_path} broken link {href}")

        if html_path != ROOT / "index.html":
            if not parser.forms:
                fail(errors, f"{html_path} missing form")
            for form in parser.forms:
                endpoint = form["endpoint"]
                if endpoint not in EXPECTED_FIELDS:
                    fail(errors, f"{html_path} unexpected endpoint {endpoint}")
                    continue
                expected = EXPECTED_FIELDS[endpoint]
                missing_fields = expected - form["fields"]
                extra_fields = form["fields"] - expected
                if missing_fields:
                    fail(errors, f"{html_path} missing API fields {sorted(missing_fields)}")
                if extra_fields:
                    fail(errors, f"{html_path} unexpected API fields {sorted(extra_fields)}")
                if endpoint.endswith("/api/quote") and not form["source"]:
                    fail(errors, f"{html_path} 417 quote form missing data-source-page")
                if endpoint.endswith("/api/leads") and "rgv-crane" in endpoint and form["locale"] not in ("en", "es"):
                    fail(errors, f"{html_path} RGV form missing locale")
                if "mailto:bwareracing@gmail.com" not in text:
                    fail(errors, f"{html_path} missing mailto fallback")

    # hub links to all 5
    hub = (ROOT / "index.html").read_text()
    for slug in SITE_PAGES:
        if f'href="/{slug}/"' not in hub:
            fail(errors, f"hub missing link to /{slug}/")

    if errors:
        print("VERIFICATION FAILED")
        for e in errors:
            print(" -", e)
        return 1
    print(f"VERIFICATION PASSED: {len(html_files)} pages, sitemaps, JSON-LD, links, API fields")
    return 0


if __name__ == "__main__":
    sys.exit(main())
