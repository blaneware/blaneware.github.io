#!/usr/bin/env python3
"""Generate the five static lead-gen sites for blaneware.github.io."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://blaneware.github.io"
EMAIL = "bwareracing@gmail.com"


def esc(value: str) -> str:
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def option_html(options, selected=""):
    out = []
    for item in options:
        if isinstance(item, tuple):
            value, label = item
        else:
            value = label = item
        sel = " selected" if value == selected else ""
        out.append(f'<option value="{esc(value)}"{sel}>{esc(label)}</option>')
    return "".join(out)


def field(label, name, kind="text", required=False, **attrs):
    extra = "".join(f' {k.replace("_", "-")}="{esc(v)}"' for k, v in attrs.items() if v is not None)
    req = " required" if required else ""
    lab = esc(label)
    data_label = f' data-label="{lab}"'
    if kind == "textarea":
        return f'<label>{lab}<textarea name="{esc(name)}"{req}{extra}{data_label}></textarea></label>'
    if kind == "select":
        options = attrs.pop("options")
        selected = attrs.pop("selected", "")
        extra = "".join(f' {k.replace("_", "-")}="{esc(v)}"' for k, v in attrs.items() if v is not None)
        return (
            f'<label>{lab}<select name="{esc(name)}"{req}{extra}{data_label}>'
            f"{option_html(options, selected)}</select></label>"
        )
    if kind == "checkbox":
        return (
            f'<label><input type="checkbox" name="{esc(name)}"{req}{extra}{data_label}> {lab}</label>'
        )
    if kind == "hidden":
        return f'<input type="hidden" name="{esc(name)}" value="{esc(attrs.get("value", ""))}">'
    return f'<label>{lab}<input type="{esc(kind)}" name="{esc(name)}"{req}{extra}{data_label}></label>'


def jsonld(site, page):
    graph = [
        {
            "@type": "WebSite",
            "name": site["name"],
            "url": site["home"],
            "description": site["description"],
            "inLanguage": page.get("lang", "en"),
        },
        {
            "@type": "Service",
            "name": site["service_name"],
            "serviceType": site["service_type"],
            "description": site["description"],
            "url": page["canonical"],
            "provider": {
                "@type": "Organization",
                "name": site["name"],
                "email": EMAIL,
                "url": site["home"],
            },
            "areaServed": site["area_served"],
        },
    ]
    faqs = page.get("faqs") or site.get("faqs")
    if faqs:
        graph.append(
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in faqs
                ],
            }
        )
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


def hreflang_tags(page):
    tags = []
    for lang, href in page.get("hreflang", []):
        tags.append(f'<link rel="alternate" hreflang="{esc(lang)}" href="{esc(href)}">')
    return "\n  ".join(tags)


def render_page(site, page):
    lang = page.get("lang", "en")
    nav = "".join(f'<a href="{esc(href)}">{esc(label)}</a>' for href, label in site["nav"])
    if page.get("lang_switch"):
        nav += f'<a class="lang-switch" href="{esc(page["lang_switch"][0])}">{esc(page["lang_switch"][1])}</a>'
    faqs_html = ""
    faqs = page.get("faqs") or []
    if faqs:
        items = "".join(
            f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs
        )
        faqs_html = f'<section class="section faq"><div class="wrap"><h2>{esc(page.get("faq_heading", "Frequently asked questions"))}</h2>{items}</div></section>'
    form_html = page.get("form_html", "")
    body = page["body"]
    return f"""<!DOCTYPE html>
<html lang="{esc(lang)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(page["title"])}</title>
  <meta name="description" content="{esc(page["description"])}">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{esc(page["canonical"])}">
  {hreflang_tags(page)}
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/assets/site.css">
  <meta property="og:title" content="{esc(page["title"])}">
  <meta property="og:description" content="{esc(page["description"])}">
  <meta property="og:url" content="{esc(page["canonical"])}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{esc(site["name"])}">
  <script type="application/ld+json">{jsonld(site, page)}</script>
</head>
<body class="{esc(site["theme"])}">
  <a class="skip" href="#content">Skip to content</a>
  <header class="site-header">
    <div class="wrap header-row">
      <a class="brand" href="{esc(site["home_path"])}"><strong>{esc(site["name"])}</strong><span>{esc(site["tagline"])}</span></a>
      <nav class="nav" aria-label="Primary">{nav}<a class="cta" href="{esc(page.get("cta_href", site["home_path"] + "#quote"))}">{esc(page.get("cta_label", site["cta"]))}</a></nav>
    </div>
  </header>
  <div id="content">
    <section class="hero"><div class="wrap hero-grid">
      <div>{page.get("hero_html", "")}</div>
      {form_html}
    </div></section>
    {body}
    {faqs_html}
  </div>
  <footer class="site-footer">
    <div class="wrap footer-grid">
      <div>
        <h2>{esc(site["name"])}</h2>
        <p>{esc(site["footer"])}</p>
        <p>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
      </div>
      <div>
        <h2>{esc(site.get("footer_areas_heading", "Pages"))}</h2>
        <p>{"".join(f'<a href="{esc(href)}">{esc(label)}</a><br>' for href, label in site["nav"])}</p>
      </div>
      <div>
        <h2>Quote matching</h2>
        <p>Independent matching service. Licensed local contractors perform the work.</p>
        <p><a href="/">All regional sites</a></p>
      </div>
    </div>
  </footer>
  <script src="/assets/forms.js" defer></script>
</body>
</html>
"""


def write(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def sitemap(urls):
    items = "\n".join(
        f"  <url><loc>{esc(u)}</loc><changefreq>weekly</changefreq></url>" for u in urls
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{items}\n</urlset>\n"
    )


def form_wrap(heading, note, form_inner, form_attrs, status_mailto=True):
    attrs = " ".join(f'{k}="{esc(v)}"' for k, v in form_attrs.items())
    fallback = form_attrs.get("data-fallback-text") or "If the form cannot send, email"
    mail = f'<p class="fine-print">{esc(fallback)} <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>' if status_mailto else ""
    return f"""
    <div class="form-card" id="quote">
      <h2>{esc(heading)}</h2>
      <p class="note">{esc(note)}</p>
      <form class="form-grid" {attrs} novalidate>
        {form_inner}
        <button class="btn" type="submit">{esc(form_attrs.get("data-submit", "Send request"))}</button>
        <div data-form-status class="form-status" role="status"></div>
        {mail}
      </form>
    </div>
"""


# ---------- site definitions ----------

ORANGE = {
    "slug": "orange-beach-seawall",
    "name": "Alabama Gulf Coast Seawall & Bulkhead",
    "tagline": "Independent quote matching",
    "theme": "theme-orange",
    "home_path": "/orange-beach-seawall/",
    "home": f"{BASE}/orange-beach-seawall/",
    "description": "Independent quote matching for seawall and bulkhead repair in Orange Beach, Gulf Shores, Ono Island, and Baldwin County.",
    "service_name": "Seawall and bulkhead quote matching",
    "service_type": "Seawall and bulkhead repair matching",
    "area_served": ["Orange Beach, AL", "Gulf Shores, AL", "Ono Island, AL", "Fairhope, AL", "Baldwin County, AL"],
    "cta": "Request quotes",
    "footer": "Independent quote-matching service for waterfront owners in Orange Beach, Gulf Shores, Ono Island, and Baldwin County. Not a marine contractor.",
    "nav": [
        ("/orange-beach-seawall/orange-beach-seawall-repair/", "Orange Beach"),
        ("/orange-beach-seawall/ono-island-bulkhead-replacement/", "Ono Island"),
        ("/orange-beach-seawall/gulf-shores-seawall-contractors/", "Gulf Shores"),
        ("/orange-beach-seawall/fairhope-mobile-bay-seawalls/", "Fairhope"),
        ("/orange-beach-seawall/cost-guide/", "Cost guide"),
        ("/orange-beach-seawall/contractors/", "Contractors"),
    ],
    "faqs": [
        ("Is this a seawall contractor?", "No. This is an independent quote-matching service. Licensed Alabama marine contractors perform the work."),
        ("Which shorelines are covered?", "Orange Beach, Gulf Shores, Ono Island, Perdido Bay, Fairhope, and other Baldwin County waterfront lots."),
        ("How do I get a reference number?", "Submit the quote form. The confirmation shows a reference number from the intake system."),
    ],
}

COASTAL = {
    "slug": "coastal-bend-seawall",
    "name": "Coastal Bend Seawall & Bulkhead",
    "tagline": "Local quote matching",
    "theme": "theme-coastal",
    "home_path": "/coastal-bend-seawall/",
    "home": f"{BASE}/coastal-bend-seawall/",
    "description": "Local quote matching for seawall and bulkhead repair in Corpus Christi, North Padre Island, Rockport, and Port Aransas.",
    "service_name": "Coastal Bend seawall quote matching",
    "service_type": "Seawall and bulkhead repair matching",
    "area_served": ["Corpus Christi, TX", "North Padre Island, TX", "Rockport, TX", "Port Aransas, TX"],
    "cta": "Get quotes",
    "footer": "Local quote-matching service for Coastal Bend waterfront owners. Independent licensed marine contractors perform the work.",
    "nav": [
        ("/coastal-bend-seawall/corpus-christi-seawall-repair/", "Corpus Christi"),
        ("/coastal-bend-seawall/north-padre-island-bulkhead-repair/", "North Padre Island"),
        ("/coastal-bend-seawall/rockport-bulkhead-repair/", "Rockport"),
        ("/coastal-bend-seawall/port-aransas-seawall-repair/", "Port Aransas"),
        ("/coastal-bend-seawall/cost-guide/", "Cost guide"),
        ("/coastal-bend-seawall/contractors/", "Contractors"),
    ],
    "faqs": [
        ("Do you repair seawalls?", "No. Independent licensed Coastal Bend marine contractors quote and perform the work."),
        ("What does seawall work cost?", "Planning ranges are about $150–$650+ per linear foot. A 100-foot residential vinyl replacement often falls between $35,000 and $80,000."),
        ("Which cities are covered?", "Corpus Christi, North Padre Island, Rockport, Port Aransas, and nearby Coastal Bend shorelines."),
    ],
}

REF417 = {
    "slug": "417-refrigeration",
    "name": "417 Commercial Refrigeration",
    "tagline": "Walk-in, ice machine, and kitchen cooling quotes",
    "theme": "theme-417",
    "home_path": "/417-refrigeration/",
    "home": f"{BASE}/417-refrigeration/",
    "description": "Urgent commercial refrigeration and ice machine quote matching for Springfield, Nixa, Ozark, Branson, and Joplin.",
    "service_name": "Commercial refrigeration quote matching",
    "service_type": "Commercial refrigeration and ice machine repair matching",
    "area_served": ["Springfield, MO", "Nixa, MO", "Ozark, MO", "Branson, MO", "Joplin, MO"],
    "cta": "Get quotes",
    "footer": "Quote-matching service for 417 commercial kitchens. Independent local technicians diagnose and repair the equipment.",
    "nav": [
        ("/417-refrigeration/springfield-commercial-refrigeration-repair/", "Springfield"),
        ("/417-refrigeration/springfield-ice-machine-repair/", "Ice machines"),
        ("/417-refrigeration/branson-commercial-refrigeration-repair/", "Branson"),
        ("/417-refrigeration/nixa-ozark-commercial-refrigeration/", "Nixa & Ozark"),
        ("/417-refrigeration/cost-guide/", "Cost guide"),
        ("/417-refrigeration/contractors/", "Contractors"),
    ],
    "faqs": [
        ("Is this a repair company?", "No. Independent local refrigeration technicians quote and perform the work."),
        ("What equipment is covered?", "Walk-in coolers and freezers, commercial ice machines, reach-ins, prep tables, and display cases."),
        ("Which cities are covered?", "Springfield, Nixa, Ozark, Branson, Joplin, and nearby 417 communities."),
    ],
}

RGV = {
    "slug": "rgv-crane-rental",
    "name": "RGV Crane & Heavy Rigging",
    "tagline": "Independent operated crane matching",
    "theme": "theme-rgv",
    "home_path": "/rgv-crane-rental/",
    "home": f"{BASE}/rgv-crane-rental/",
    "description": "Operated crane rental and heavy rigging quote matching for Brownsville, McAllen, Harlingen, and Edinburg.",
    "service_name": "RGV crane and rigging quote matching",
    "service_type": "Operated crane rental and heavy rigging matching",
    "area_served": ["Brownsville, TX", "McAllen, TX", "Harlingen, TX", "Edinburg, TX", "Port of Brownsville"],
    "cta": "Request quotes",
    "footer": "Independent matching service for Rio Grande Valley crane and rigging requests. This site does not own cranes.",
    "nav": [
        ("/rgv-crane-rental/brownsville-crane-rental/", "Brownsville"),
        ("/rgv-crane-rental/starbase-port-heavy-rigging/", "Port & Starbase"),
        ("/rgv-crane-rental/harlingen-mcallen-crane-rental/", "Mid-Valley"),
        ("/rgv-crane-rental/boom-truck-hvac-lifts/", "Boom trucks"),
        ("/rgv-crane-rental/cost-guide/", "Cost guide"),
        ("/rgv-crane-rental/contractors/", "Contractors"),
    ],
    "faqs": [
        ("Do you own cranes?", "No. Independent NCCCO-certified operators and rigging crews quote and perform the lifts."),
        ("What areas are covered?", "Brownsville, the Port of Brownsville, Starbase / SH 4, Harlingen, McAllen, Pharr, and Edinburg."),
        ("What does crane time cost?", "2026 planning benchmarks are about $155–$595 per hour, with many jobs carrying a 4-hour minimum."),
    ],
}

AMARILLO = {
    "slug": "amarillo-crane-rental",
    "name": "Panhandle Crane & Rigging",
    "tagline": "Operated crane quotes for the Texas Panhandle",
    "theme": "theme-amarillo",
    "home_path": "/amarillo-crane-rental/",
    "home": f"{BASE}/amarillo-crane-rental/",
    "description": "Operated crane rental and heavy rigging quotes for Amarillo, Lubbock, Borger, and Canyon.",
    "service_name": "Panhandle crane and rigging quote matching",
    "service_type": "Operated crane rental and heavy rigging matching",
    "area_served": ["Amarillo, TX", "Lubbock, TX", "Borger, TX", "Canyon, TX", "Texas Panhandle"],
    "cta": "Request quotes",
    "footer": "Independent matching service for Panhandle crane and rigging requests. Independent operators perform the lifts.",
    "nav": [
        ("/amarillo-crane-rental/amarillo-crane-rental/", "Amarillo"),
        ("/amarillo-crane-rental/panhandle-data-center-industrial-lifts/", "Industrial lifts"),
        ("/amarillo-crane-rental/boom-truck-hvac-lifts-amarillo/", "Boom trucks"),
        ("/amarillo-crane-rental/borger-dumas-pampa-crane-service/", "Regional"),
        ("/amarillo-crane-rental/cost-guide/", "Cost guide"),
        ("/amarillo-crane-rental/contractors/", "Contractors"),
    ],
    "faqs": [
        ("Does this service own cranes?", "No. Independent NCCCO-certified operators and rigging crews quote the work."),
        ("Which Panhandle cities are covered?", "Amarillo, Canyon, Borger, Dumas, Pampa, Claude, and nearby Panhandle job sites, including Lubbock-area requests routed as Other Panhandle."),
        ("What are typical hourly ranges?", "2026 planning benchmarks commonly fall between $155 and $595 per hour, often with a 4-hour minimum."),
    ],
}


def orange_quote(default_area=""):
    areas = ["", "Orange Beach", "Ono Island", "Gulf Shores / Little Lagoon", "Perdido Bay / Terry Cove", "Fairhope / Eastern Shore", "Other Baldwin County"]
    area_opts = [("", "Select an area")] + [(a, a) for a in areas[1:]]
    inner = "".join([
        '<div class="hp" aria-hidden="true"><label>Company website<input name="companyWebsite" tabindex="-1" autocomplete="off"></label></div>',
        field("Name", "name", required=True, maxlength="120", autocomplete="name"),
        field("Phone", "phone", "tel", required=True, maxlength="40", autocomplete="tel"),
        field("Email", "email", "email", required=True, maxlength="160", autocomplete="email"),
        field("Waterfront area", "waterfrontArea", "select", required=True, options=area_opts, selected=default_area),
        field("Service needed", "serviceNeeded", "select", required=True, options=[
            ("", "Select a service"),
            "Full Vinyl / Composite Seawall Replacement",
            "Wooden Bulkhead Repair / Face Boards / Tiebacks",
            "Sinkhole / Soil Loss Behind Wall",
            "Riprap / Shoreline Stabilization",
            "Seawall + Dock / Boat Lift",
        ]),
        field("Approximate linear feet", "linearFeet", "select", options=[("", "Optional"), "Under 50 ft", "50–100 ft", "100–200 ft", "200+ ft", "Not sure"]),
        field("Barge vs. land access", "accessType", "select", options=[("", "Optional"), "Land access", "Barge / water access", "Either or not sure"]),
        field("Timeline / urgency", "timeline", "select", required=True, options=[
            ("", "Select a timeline"),
            "Emergency — wall is failing now",
            "Within 30 days",
            "1–3 months",
            "Planning ahead",
            "Not sure",
        ]),
        field("Project notes", "notes", "textarea", maxlength="2000"),
    ])
    return form_wrap(
        "Request waterfront quotes",
        "No phone tree. The form is the intake. A confirmation screen gives you a reference number.",
        inner,
        {
            "data-endpoint": "https://orange-beach-seawall.apps.grok.bot/api/quotes",
            "data-mailto": f"mailto:{EMAIL}",
            "data-submit": "Request seawall quotes",
            "data-success-title": "Quote request received",
            "data-success-lead": "Keep this reference number for follow-up.",
        },
    )


def orange_partner():
    inner = "".join([
        '<div class="hp" aria-hidden="true"><label>Company website<input name="companyWebsite" tabindex="-1" autocomplete="off"></label></div>',
        field("Company name", "companyName", required=True, maxlength="160"),
        field("Contact name", "contactName", required=True, maxlength="120"),
        field("Phone", "phone", required=True, maxlength="40"),
        field("Email", "email", "email", required=True, maxlength="160"),
        field("Alabama license or credential notes", "licenseInfo", maxlength="200"),
        field("Areas you serve", "serviceArea", required=True, maxlength="200"),
        field("Notes", "notes", "textarea", maxlength="2000"),
    ])
    return form_wrap(
        "Contractor partner inquiry",
        "Licensed Baldwin County and Gulf Coast marine contractors can request pre-qualified waterfront requests.",
        inner,
        {
            "data-endpoint": "https://orange-beach-seawall.apps.grok.bot/api/partners",
            "data-mailto": f"mailto:{EMAIL}",
            "data-submit": "Send partner inquiry",
            "data-success-title": "Partner inquiry received",
            "data-success-lead": "Keep this reference number.",
        },
    )


def coastal_quote(source_page, default_city=""):
    inner = "".join([
        field("", "source_page", "hidden", value=source_page),
        '<div class="hp" aria-hidden="true"><label>Company website<input name="company_website" tabindex="-1" autocomplete="off"></label></div>',
        field("Name", "name", required=True, maxlength="120", autocomplete="name"),
        field("Phone", "phone", "tel", required=True, maxlength="40", autocomplete="tel"),
        field("Email", "email", "email", required=True, maxlength="160", autocomplete="email"),
        field("City / Area", "city", "select", required=True, selected=default_city, options=[
            ("", "Select area"), "Corpus Christi", "North Padre Island", "Rockport", "Port Aransas", "Other Coastal Bend"
        ]),
        field("Property Type", "property_type", "select", required=True, options=[
            ("", "Select property type"), "Canal Home", "Bayfront", "HOA", "Commercial"
        ]),
        field("Service Needed", "service_needed", "select", required=True, options=[
            ("", "Select service"), "Full Replacement", "Repair & Tie-Backs", "Cap Replacement", "Storm Damage", "Erosion & Riprap"
        ]),
        field("Approx. Linear Feet", "linear_feet", "number", min="1", max="20000", data_json="number"),
        field("Timeline", "timeline", "select", required=True, options=[("", "Select timeline"), "Urgent", "1–3 Months", "Planning"]),
        field("Notes", "notes", "textarea", maxlength="2000"),
    ])
    return form_wrap(
        "Request local quotes",
        "Tell us about the shoreline. Independent marine contractors who serve your area can quote the work.",
        inner,
        {
            "data-endpoint": "https://coastal-bend-seawall.apps.grok.bot/api/leads",
            "data-mailto": f"mailto:{EMAIL}",
            "data-submit": "Get quotes from local specialists",
            "data-success-title": "Quote request received",
            "data-success-lead": "Keep this reference number.",
        },
    )


def coastal_partner():
    inner = "".join([
        '<div class="hp" aria-hidden="true"><label>Company website<input name="company_website" tabindex="-1" autocomplete="off"></label></div>',
        field("Company name", "company_name", required=True, maxlength="160"),
        field("Contact name", "contact_name", required=True, maxlength="120"),
        field("Phone", "phone", "tel", required=True, maxlength="40"),
        field("Email", "email", "email", required=True, maxlength="160"),
        field("Service areas", "service_areas", required=True, maxlength="240"),
        field("Notes", "notes", "textarea", maxlength="2000"),
    ])
    return form_wrap(
        "Partner with us",
        "Coastal Bend marine contractors can request exclusive seawall and bulkhead lead routing.",
        inner,
        {
            "data-endpoint": "https://coastal-bend-seawall.apps.grok.bot/api/partners",
            "data-mailto": f"mailto:{EMAIL}",
            "data-submit": "Send partnership request",
            "data-success-title": "Partner inquiry received",
            "data-success-lead": "Keep this reference number.",
        },
    )


def quote_417(source_page, default_city="", default_equipment=""):
    inner = "".join([
        '<div class="hp" aria-hidden="true"><label>Company website<input name="companyWebsite" tabindex="-1" autocomplete="off"></label></div>',
        field("Business name", "businessName", required=True, maxlength="120", autocomplete="organization"),
        field("Contact name", "contactName", required=True, maxlength="80", autocomplete="name"),
        field("Phone", "phone", "tel", required=True, maxlength="25", autocomplete="tel"),
        field("Email", "email", "email", required=True, maxlength="120", autocomplete="email"),
        field("City", "city", "select", required=True, selected=default_city, options=[
            ("", "Select city"), "Springfield", "Nixa", "Ozark", "Branson", "Joplin", "Other 417"
        ]),
        field("Equipment type", "equipmentType", "select", required=True, selected=default_equipment, options=[
            ("", "Select equipment"), "Walk-In Cooler", "Walk-In Freezer", "Commercial Ice Machine",
            "Reach-In or Prep Table", "Display Case", "Other"
        ]),
        field("Urgency", "urgency", "select", required=True, options=[
            ("", "Select urgency"), "Emergency Down Now", "Within 24–48 Hours", "Routine Maintenance or Quote"
        ]),
        field("Brand / model (optional)", "brandModel", maxlength="120"),
        field("Issue description", "issueDescription", "textarea", required=True, maxlength="2000", minlength="8"),
    ])
    return form_wrap(
        "Request a repair quote",
        "Most managers finish this in about 30 seconds. No account required.",
        inner,
        {
            "data-endpoint": "https://417-refrigeration.apps.grok.bot/api/quote",
            "data-mailto": f"mailto:{EMAIL}",
            "data-source-page": source_page,
            "data-submit": "Get fast local quotes",
            "data-success-title": "Request received",
            "data-success-lead": "Keep this reference number for your records.",
        },
    )


def partner_417():
    inner = "".join([
        '<div class="hp" aria-hidden="true"><label>Company website<input name="companyWebsite" tabindex="-1" autocomplete="off"></label></div>',
        field("Company name", "companyName", required=True, maxlength="120"),
        field("Contact name", "contactName", required=True, maxlength="80"),
        field("Phone", "phone", "tel", required=True, maxlength="25"),
        field("Email", "email", "email", required=True, maxlength="120"),
        field("Cities / counties you cover", "serviceArea", required=True, maxlength="160"),
        field("Notes (optional)", "notes", "textarea", maxlength="2000"),
    ])
    return form_wrap(
        "Tell us about your service company",
        "Share coverage, equipment focus, and how you handle emergency calls.",
        inner,
        {
            "data-endpoint": "https://417-refrigeration.apps.grok.bot/api/partner",
            "data-mailto": f"mailto:{EMAIL}",
            "data-submit": "Send partner inquiry",
            "data-success-title": "Partner inquiry received",
            "data-success-lead": "Keep this reference number.",
        },
    )


def rgv_quote(locale="en", default_city="", default_service=""):
    es = locale == "es"
    cities = [
        ("", "Seleccione…" if es else "Select…"),
        ("Brownsville", "Brownsville"),
        ("Port of Brownsville", "Puerto de Brownsville" if es else "Port of Brownsville"),
        ("Starbase / SH 4", "Starbase / SH 4"),
        ("Harlingen", "Harlingen"),
        ("McAllen / Pharr", "McAllen / Pharr"),
        ("Other RGV", "Otro sitio en el Valle" if es else "Other RGV"),
    ]
    services = [
        ("", "Seleccione…" if es else "Select…"),
        ("Operated Crane Rental", "Grúa con operador" if es else "Operated Crane Rental"),
        ("Boom Truck / HVAC Lift", "Camión grúa / HVAC" if es else "Boom Truck / HVAC Lift"),
        ("Heavy Rigging / Machinery Moving", "Maniobras / maquinaria" if es else "Heavy Rigging / Machinery Moving"),
        ("Multi-Day Industrial / Port Lift", "Izaje industrial / puerto" if es else "Multi-Day Industrial / Port Lift"),
    ]
    tonnage = [
        ("", "Seleccione…" if es else "Select…"),
        ("Under 10 tons", "Menos de 10 toneladas" if es else "Under 10 tons"),
        ("10–30 tons", "10–30 toneladas" if es else "10–30 tons"),
        ("30–60 tons", "30–60 toneladas" if es else "30–60 tons"),
        ("60–100 tons", "60–100 toneladas" if es else "60–100 tons"),
        ("100+ tons", "Más de 100 toneladas" if es else "100+ tons"),
        ("Not sure yet", "Aún no estoy seguro" if es else "Not sure yet"),
    ]
    urgency = [
        ("", "Seleccione…" if es else "Select…"),
        ("Same day / emergency", "El mismo día / emergencia" if es else "Same day / emergency"),
        ("Within 48 hours", "En 48 horas" if es else "Within 48 hours"),
        ("This week", "Esta semana" if es else "This week"),
        ("Next 2 weeks", "Próximas 2 semanas" if es else "Next 2 weeks"),
        ("Planning / flexible date", "Planeación / fecha flexible" if es else "Planning / flexible date"),
    ]
    inner = "".join([
        '<div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>',
        field("Nombre" if es else "Name", "name", required=True, autocomplete="name"),
        field("Empresa (opcional)" if es else "Company (optional)", "company", autocomplete="organization"),
        field("Teléfono" if es else "Phone", "phone", "tel", required=True, autocomplete="tel"),
        field("Correo electrónico" if es else "Email", "email", "email", required=True, autocomplete="email"),
        field("Ciudad / ubicación del sitio" if es else "City / job site location", "city", "select", required=True, selected=default_city, options=cities),
        field("Servicio necesario" if es else "Service needed", "service", "select", required=True, selected=default_service, options=services),
        field("Peso estimado / tonelaje" if es else "Estimated load weight / crane tonnage", "tonnage", "select", options=tonnage),
        field("Fecha objetivo / urgencia" if es else "Target lift date / urgency", "urgency", "select", required=True, options=urgency),
        field("Notas del trabajo" if es else "Job notes", "notes", "textarea", maxlength="4000"),
    ])
    return form_wrap(
        "Solicite una cotización de grúa operada" if es else "Request an operated crane quote",
        "Indique el sitio, el tipo de izaje y la fecha." if es else "Tell us the job site, lift type, and timing.",
        inner,
        {
            "data-endpoint": "https://rgv-crane-rental.apps.grok.bot/api/leads",
            "data-mailto": f"mailto:{EMAIL}",
            "data-locale": locale,
            "data-submit": "Enviar solicitud" if es else "Send quote request",
            "data-success-title": "Solicitud recibida" if es else "Quote request received",
            "data-success-lead": "Guarde este número de referencia." if es else "Keep this reference number.",
            "data-network": "Error de red. Intente de nuevo." if es else "Network error. Please try again.",
            "data-fallback-text": "Si el formulario no puede enviarse, escriba a" if es else "If the form cannot send, email",
        },
    )


def rgv_partner():
    inner = "".join([
        '<div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>',
        field("Company", "company", required=True, autocomplete="organization"),
        field("Contact name", "contactName", required=True, autocomplete="name"),
        field("Phone", "phone", "tel", required=True, autocomplete="tel"),
        field("Email", "email", "email", required=True, autocomplete="email"),
        field("Cranes and rigging equipment you operate", "equipment", "textarea", required=True),
        field("RGV cities or corridors you cover", "serviceArea", required=True),
        field("NCCCO or equivalent certified operators on crew", "ncccoCertified", "checkbox"),
        field("Notes (optional)", "notes", "textarea", maxlength="4000"),
    ])
    return form_wrap(
        "Operator partner inquiry",
        "Independent RGV crane companies and rigging crews can inquire about pre-qualified lift requests.",
        inner,
        {
            "data-endpoint": "https://rgv-crane-rental.apps.grok.bot/api/partners",
            "data-mailto": f"mailto:{EMAIL}",
            "data-submit": "Send partner inquiry",
            "data-success-title": "Partner inquiry received",
            "data-success-lead": "Keep this reference number.",
        },
    )


def amarillo_quote(default_city="", default_service=""):
    inner = "".join([
        '<div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>',
        field("Name", "name", required=True, maxlength="80", autocomplete="name"),
        field("Company", "company", required=True, maxlength="120", autocomplete="organization"),
        field("Phone", "phone", "tel", required=True, maxlength="40", autocomplete="tel", data_min_digits="10", data_max_digits="15"),
        field("Email", "email", "email", required=True, maxlength="120", autocomplete="email"),
        field("City / job site", "city", "select", required=True, selected=default_city, options=[
            ("", "Select a location"), "Amarillo", "Claude / Armstrong County", "Canyon", "Borger", "Dumas", "Pampa", "Other Panhandle"
        ]),
        field("Service needed", "serviceNeeded", "select", required=True, selected=default_service, options=[
            ("", "Select a service"), "Operated Crane Rental", "Boom Truck / HVAC Lift",
            "Heavy Rigging / Machinery Moving", "Multi-Day Industrial / Data-Center Lift"
        ]),
        field("Load weight", "loadWeight", "select", options=[
            ("", "Optional"), "Unknown / need help sizing", "Under 5 tons", "5–15 tons", "15–40 tons", "40–90 tons",
            "90+ tons / heavy lift study needed"
        ]),
        field("Target timing", "targetTiming", "select", required=True, options=[
            ("", "Select timing"), "Emergency / same day", "Within 48 hours", "This week", "Next 2 weeks",
            "Planning / bid stage", "Specific date (add in notes)"
        ]),
        field("Job notes", "jobNotes", "textarea", maxlength="2000"),
    ])
    return form_wrap(
        "Request an operated crane or rigging quote",
        "Send the lift details. Independent operators quote the work.",
        inner,
        {
            "data-endpoint": "https://amarillo-crane-rental.apps.grok.bot/api/quotes",
            "data-mailto": f"mailto:{EMAIL}",
            "data-min-name": "2",
            "data-submit": "Send quote request",
            "data-success-title": "Quote request received",
            "data-success-lead": "Keep this reference number.",
        },
    )


def amarillo_partner():
    inner = "".join([
        '<div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>',
        field("Company name", "companyName", required=True, maxlength="120"),
        field("Contact name", "contactName", required=True, maxlength="80"),
        field("Phone", "phone", "tel", required=True, maxlength="40"),
        field("Email", "email", "email", required=True, maxlength="120"),
        field("Primary service area", "serviceArea", "select", required=True, options=[
            ("", "Select an area"), "Amarillo / Canyon", "Claude / Armstrong & Carson County",
            "Borger / Dumas / Pampa", "Hereford / west Panhandle", "Entire Texas Panhandle"
        ]),
        field("Equipment", "equipment", "textarea", maxlength="500"),
        field("NCCCO operators on crew", "ncccoCrew", "select", options=[
            ("", "Optional"), "Yes, NCCCO operators on crew", "Some certified operators",
            "Working toward certification", "Rigging crew, no crane"
        ]),
        field("Notes", "notes", "textarea", maxlength="2000"),
    ])
    return form_wrap(
        "Operator partner inquiry",
        "Local crane companies and rigging crews can inquire about pre-qualified Panhandle lift requests.",
        inner,
        {
            "data-endpoint": "https://amarillo-crane-rental.apps.grok.bot/api/partners",
            "data-mailto": f"mailto:{EMAIL}",
            "data-submit": "Send partner inquiry",
            "data-success-title": "Partner inquiry received",
            "data-success-lead": "Keep this reference number.",
        },
    )


def hero(kicker, h1, lede, extra=""):
    return f"""
  <p class="kicker">{esc(kicker)}</p>
  <h1>{esc(h1)}</h1>
  <p class="lede">{esc(lede)}</p>
  {extra}
"""


def prose_page(kicker, h1, paragraphs, sections):
    hero_html = hero(kicker, h1, paragraphs[0], "".join(f"<p>{esc(p)}</p>" for p in paragraphs[1:]))
    body = ['<section class="section"><div class="wrap">']
    for heading, paras in sections:
        body.append(f"<h2>{esc(heading)}</h2>")
        for p in paras:
            body.append(f"<p>{p}</p>" if p.startswith("<") else f"<p>{esc(p)}</p>")
    body.append("</div></section>")
    return hero_html, "".join(body)


def page(site, path, title, description, body, form_html, faqs=None, lang="en", hreflang=None, lang_switch=None, cta_href=None, cta_label=None, faq_heading=None):
    canonical = BASE + path
    hero_html = ""
    rest = body
    if isinstance(body, tuple):
        hero_html, rest = body
    rec = {
        "path": path,
        "canonical": canonical,
        "title": title,
        "description": description,
        "hero_html": hero_html,
        "body": rest,
        "form_html": form_html,
        "faqs": faqs if faqs is not None else site.get("faqs"),
        "lang": lang,
        "hreflang": hreflang or [],
        "lang_switch": lang_switch,
        "faq_heading": faq_heading or ("Preguntas frecuentes" if lang == "es" else "Frequently asked questions"),
    }
    if cta_href:
        rec["cta_href"] = cta_href
    if cta_label:
        rec["cta_label"] = cta_label
    return rec


def build():
    pages = []

    # Orange Beach
    pages += [
        page(ORANGE, "/orange-beach-seawall/",
             "Orange Beach & Gulf Shores Seawall Quotes | Alabama Gulf Coast",
             ORANGE["description"],
             prose_page("Orange Beach · Gulf Shores · Baldwin County",
                        "Seawall and bulkhead quotes for canal lots and bayfront homes",
                        ["Tell us about the wall, the access, and the shoreline. We match waterfront homeowners, HOAs, and marinas with independent licensed Alabama marine contractors.",
                         "This is an independent quote-matching service. We do not perform seawall or bulkhead work."],
                        [("Work owners ask about most",
                          ["Vinyl and composite seawall replacement, wooden bulkhead repair, sinkhole stabilization, riprap, and dock coordination."]),
                         ("Local coverage",
                          ['<a href="/orange-beach-seawall/orange-beach-seawall-repair/">Orange Beach, Terry Cove, and Cotton Bayou</a> canal walls.',
                           '<a href="/orange-beach-seawall/ono-island-bulkhead-replacement/">Ono Island and Perdido Bay</a> bulkhead replacement.',
                           '<a href="/orange-beach-seawall/gulf-shores-seawall-contractors/">Gulf Shores, Lagoon Pass, Little Lagoon, and Fort Morgan</a> shoreline work.',
                           '<a href="/orange-beach-seawall/fairhope-mobile-bay-seawalls/">Fairhope and the Eastern Shore</a> Mobile Bay bulkheads.'])]),
             orange_quote()),
        page(ORANGE, "/orange-beach-seawall/orange-beach-seawall-repair/",
             "Orange Beach Seawall Repair | Terry Cove & Cotton Bayou",
             "Request seawall and bulkhead repair quotes for Orange Beach, Terry Cove, and Cotton Bayou canal walls.",
             prose_page("Orange Beach · Terry Cove · Cotton Bayou", "Orange Beach seawall and bulkhead repair",
                        ["Canal walls in Orange Beach take boat wake, tidal swing, and sandy backfill. Owners often need face-board repair, tieback work, or a full vinyl sheet-pile replacement."],
                        [("What fails on these walls", ["Timber bulkheads lose face boards first, then the cap and tie rods. Vinyl sheet piling is a common replacement choice on Orange Beach canals."]),
                         ("Permits in the city", ["The City of Orange Beach lists seawalls and bulkheads under site permits. Work in the water typically involves the U.S. Army Corps of Engineers and ADEM."])]),
             orange_quote("Orange Beach")),
        page(ORANGE, "/orange-beach-seawall/ono-island-bulkhead-replacement/",
             "Ono Island Bulkhead Replacement | Perdido Bay Quotes",
             "Match with marine contractors for Ono Island and Perdido Bay bulkhead replacement, vinyl conversions, and tieback repairs.",
             prose_page("Ono Island · Perdido Bay", "Ono Island bulkhead replacement",
                        ["Ono Island and nearby Perdido Bay lots often need a full bulkhead replacement, a timber-to-vinyl conversion, or tieback and deadman repairs."],
                        [("Island access changes the estimate", ["Some Ono Island walls can be reached from the lot. Others need a barge."]),
                         ("Who permits Ono Island", ["Ono Island is not in the Orange Beach permitting area. Projects go through the Baldwin County Building Department, and waterfront work can also involve the Corps and ADEM."])]),
             orange_quote("Ono Island")),
        page(ORANGE, "/orange-beach-seawall/gulf-shores-seawall-contractors/",
             "Gulf Shores Seawall Contractors | Lagoon Pass & Little Lagoon",
             "Compare Gulf Shores seawall repair, bulkhead replacement, and riprap quotes for Lagoon Pass, Little Lagoon, and Fort Morgan.",
             prose_page("Gulf Shores · Lagoon Pass · Little Lagoon · Fort Morgan", "Gulf Shores seawall repair and shoreline protection",
                        ["Gulf Shores waterfront work ranges from canal and lagoon bulkheads to riprap on more open shoreline."],
                        [("Repair, replacement, or riprap", ["A lagoon bulkhead with rotten face boards may still be a repair if the piles and tiebacks are sound. On some banks, riprap is the better fit."]),
                         ("Local review", ["Canal and lagoon bulkheads can still need city permits plus Corps and ADEM review when the work affects water bottoms."])]),
             orange_quote("Gulf Shores / Little Lagoon")),
        page(ORANGE, "/orange-beach-seawall/fairhope-mobile-bay-seawalls/",
             "Fairhope & Mobile Bay Seawalls | Eastern Shore Bulkheads",
             "Eastern Shore bulkhead and shoreline quotes for Fairhope, Daphne, Point Clear, and Spanish Fort.",
             prose_page("Fairhope · Daphne · Point Clear · Spanish Fort", "Mobile Bay bulkheads on the Eastern Shore",
                        ["Fairhope, Daphne, Point Clear, and Spanish Fort shorelines sit on Mobile Bay, where fetch, clay banks, and older bulkheads create a different repair picture from Orange Beach canals."],
                        [("Bay walls and bank loss", ["An Eastern Shore bulkhead can fail at the toe, at the tiebacks, or behind the wall where runoff and wave splash carry soil out."]),
                         ("Baldwin County shoreline", ["Jurisdiction depends on the parcel. City limits, unincorporated Baldwin County, and state or federal review can all apply."])]),
             orange_quote("Fairhope / Eastern Shore")),
        page(ORANGE, "/orange-beach-seawall/cost-guide/",
             "2026 Orange Beach Seawall Cost & Permit Guide | Baldwin County",
             "2026 Orange Beach seawall cost benchmarks from city permit-declared values, plus USACE, ADEM, and local permit notes.",
             prose_page("2026 planning notes · Orange Beach and Baldwin County", "Seawall and bulkhead cost and permit guide",
                        ["The dollar figures below are permit-declared project values from City of Orange Beach records. They are not contractor quotes."],
                        [("Permit-declared benchmarks",
                          ["ST26-000003: 75 feet of face-board replacement with vinyl sheets, declared value $29,000.",
                           "ST26-000145: 166-foot vinyl seawall replacement, declared value $70,000.",
                           "ST26-000035: vinyl sheet-pile seawall work totaling 256 feet, declared value $96,000."]),
                         ("Permit overview", ["Confirm current requirements with the city, county, ADEM, and the U.S. Army Corps of Engineers before work starts."])]),
             orange_quote()),
        page(ORANGE, "/orange-beach-seawall/contractors/",
             "Baldwin County Marine Contractor Partners | Seawall Requests",
             "Licensed Baldwin County and Gulf Coast marine contractors can request pre-qualified waterfront seawall and bulkhead quote requests.",
             prose_page("For Baldwin County and Gulf Coast marine contractors", "Receive pre-qualified waterfront seawall requests",
                        ["Homeowners, canal-lot owners, HOAs, and marinas send wall details through this site. Independent licensed contractors can ask to receive those requests."],
                        [("How partner matching works", ["A request is a homeowner inquiry, not a signed job. You review the facts and quote the owner directly."])]),
             orange_partner(), cta_href="/orange-beach-seawall/contractors/#quote", cta_label="Partner inquiry"),
    ]

    # Coastal Bend
    pages += [
        page(COASTAL, "/coastal-bend-seawall/",
             "Coastal Bend Seawall & Bulkhead Quotes | Corpus Christi to Port Aransas",
             COASTAL["description"],
             prose_page("Corpus Christi · North Padre Island · Rockport · Port Aransas",
                        "Get quotes from local Coastal Bend seawall and bulkhead specialists",
                        ["A transparent quote-matching service for waterfront homeowners, HOAs, and commercial dock owners."],
                        [("Planning ranges", ["Typical regional work runs about $150–$650+ per linear foot. A 100-foot residential vinyl bulkhead replacement often falls between $35,000 and $80,000."]),
                         ("Service areas",
                          ['<a href="/coastal-bend-seawall/corpus-christi-seawall-repair/">Corpus Christi</a> bayfront homes and marina edges.',
                           '<a href="/coastal-bend-seawall/north-padre-island-bulkhead-repair/">North Padre Island</a> canal-front homes.',
                           '<a href="/coastal-bend-seawall/rockport-bulkhead-repair/">Rockport and Fulton</a> waterfront and canal bulkheads.',
                           '<a href="/coastal-bend-seawall/port-aransas-seawall-repair/">Port Aransas</a> Mustang Island bulkheads and docks.'])]),
             coastal_quote("/")),
        page(COASTAL, "/coastal-bend-seawall/corpus-christi-seawall-repair/",
             "Corpus Christi Seawall Repair Quotes | Bayfront & Waterfront",
             "Request Corpus Christi seawall and bulkhead quotes for bayfront, marina, and residential waterfront properties.",
             prose_page("Corpus Christi waterfront", "Corpus Christi seawall repair and bulkhead replacement quotes",
                        ["Bayfront homes, marina edges, and residential seawalls around Corpus Christi Bay need contractors who know local soils, tide, and access."],
                        [("Bayfront and residential seawalls", ["A wall that looks sound from the yard can still be losing soil through joints, failing at the toe, or pulling away from tired tie-backs."])]),
             coastal_quote("/corpus-christi-seawall-repair", "Corpus Christi")),
        page(COASTAL, "/coastal-bend-seawall/north-padre-island-bulkhead-repair/",
             "North Padre Island Bulkhead Repair | Canal Home Quotes",
             "North Padre Island canal bulkhead repair and replacement quotes.",
             prose_page("North Padre Island canal homes", "North Padre Island bulkhead repair for canal-front homes",
                        ["Canal bulkheads on North Padre Island face wake, tide, and storm surge in a tight residential setting."],
                        [("HOA and permit considerations", ["Canal neighborhoods often have HOA design rules for wall height, cap finish, and construction hours."])]),
             coastal_quote("/north-padre-island-bulkhead-repair", "North Padre Island")),
        page(COASTAL, "/coastal-bend-seawall/rockport-bulkhead-repair/",
             "Rockport Bulkhead Repair | Fulton Waterfront Quotes",
             "Rockport and Fulton bulkhead repair and replacement quotes for waterfront and canal properties on Aransas Bay.",
             prose_page("Rockport and Fulton", "Rockport and Fulton bulkhead repair quotes",
                        ["Waterfront and canal bulkheads around Rockport and Fulton take bay weather, wake, and storm recovery work."],
                        [("Repair, replacement, and storm follow-up", ["Some walls can be saved with tie-back repair, panel replacement, or a new cap. Others have moved far enough that replacement is the durable option."])]),
             coastal_quote("/rockport-bulkhead-repair", "Rockport")),
        page(COASTAL, "/coastal-bend-seawall/port-aransas-seawall-repair/",
             "Port Aransas Seawall Repair | Mustang Island Bulkhead Quotes",
             "Port Aransas and Mustang Island seawall, bulkhead, and dock-edge quotes.",
             prose_page("Port Aransas and Mustang Island", "Port Aransas seawall and bulkhead repair quotes",
                        ["Mustang Island bulkheads and docks see tide, ferry and boat traffic, salt air, and storm surge."],
                        [("Access, depth, and island logistics", ["Water depth and whether a crew can stage from land change both schedule and price. Some Port Aransas jobs need barge access."])]),
             coastal_quote("/port-aransas-seawall-repair", "Port Aransas")),
        page(COASTAL, "/coastal-bend-seawall/cost-guide/",
             "Coastal Bend Seawall & Bulkhead Cost Guide | Price per Linear Foot",
             "Coastal Bend seawall and bulkhead cost guide: typical ranges of $150–$650+ per linear foot.",
             prose_page("Transparent pricing", "Coastal Bend seawall and bulkhead cost guide",
                        ["Use these regional ranges to budget repair or replacement. They are planning figures, not contractor quotes."],
                        [("Per linear foot", ["$150–$650+ typical Coastal Bend range. Simple repairs sit toward the lower end."]),
                         ("100-ft residential vinyl replacement", ["$35,000–$80,000 is a common planning range. Confirm scope with bidding contractors."])]),
             coastal_quote("/cost-guide")),
        page(COASTAL, "/coastal-bend-seawall/contractors/",
             "Partner With Us | Coastal Bend Marine Contractors",
             "Coastal Bend marine contractors can request exclusive seawall and bulkhead lead routing.",
             prose_page("For local marine contractors", "Partner with us",
                        ["Request exclusive lead routing in your Coastal Bend service area. We match waterfront owners with independent licensed contractors."],
                        [("Who this is for", ["Marine contractors who repair or replace seawalls and bulkheads in Corpus Christi, North Padre Island, Rockport, Port Aransas, or nearby communities."])]),
             coastal_partner(), cta_href="/coastal-bend-seawall/contractors/#quote", cta_label="Partner inquiry"),
    ]

    # 417
    pages += [
        page(REF417, "/417-refrigeration/",
             "Fast Commercial Refrigeration & Ice Machine Repair Quotes in Springfield & SW Missouri",
             REF417["description"],
             prose_page("417 commercial kitchens", "Fast commercial refrigeration and ice machine repair quotes in Springfield and SW Missouri",
                        ["When a walk-in cooler, walk-in freezer, or ice machine goes down, product and service stop with it. Send one request and get matched with independent local refrigeration technicians."],
                        [("Coverage",
                          ['<a href="/417-refrigeration/springfield-commercial-refrigeration-repair/">Springfield commercial refrigeration</a>',
                           '<a href="/417-refrigeration/springfield-ice-machine-repair/">Springfield ice machine repair</a>',
                           '<a href="/417-refrigeration/branson-commercial-refrigeration-repair/">Branson hospitality refrigeration</a>',
                           '<a href="/417-refrigeration/nixa-ozark-commercial-refrigeration/">Nixa, Ozark, and Republic</a>'])]),
             quote_417("/")),
        page(REF417, "/417-refrigeration/springfield-commercial-refrigeration-repair/",
             "Springfield Commercial Refrigeration Repair Quotes | 417 Commercial Refrigeration",
             "Request commercial refrigeration repair quotes for Springfield, MO restaurants, grocery stores, and commercial kitchens.",
             prose_page("Springfield & Greene County", "Commercial refrigeration repair quotes for Springfield kitchens",
                        ["Springfield restaurants, grocers, campus kitchens, and commissaries lose product quickly when a walk-in warms up."],
                        [("Built for Springfield operators", ["This matching service collects the details a commercial technician needs: box type, temperature symptoms, and how fast product is at risk."])]),
             quote_417("/springfield-commercial-refrigeration-repair", "Springfield")),
        page(REF417, "/417-refrigeration/springfield-ice-machine-repair/",
             "Springfield Commercial Ice Machine Repair | 417 Commercial Refrigeration",
             "Commercial ice machine repair and descaling quotes in Springfield and Greene County.",
             prose_page("Springfield & Greene County ice machines", "Commercial ice machine repair and descaling quotes",
                        ["Bars, hotels, hospitals, and restaurants in Springfield cannot run a full shift on bagged ice for long."],
                        [("Common Springfield ice machine calls", ["Hard water scale, dirty condensers, failed water valves, and harvest problems show up across Hoshizaki, Manitowoc, Scotsman, and Ice-O-Matic equipment."])]),
             quote_417("/springfield-ice-machine-repair", "Springfield", "Commercial Ice Machine")),
        page(REF417, "/417-refrigeration/branson-commercial-refrigeration-repair/",
             "Branson Commercial Refrigeration Repair Quotes | 417 Commercial Refrigeration",
             "Commercial refrigeration and ice machine quote matching for Branson hospitality, resorts, theaters, and restaurants.",
             prose_page("Branson hospitality & restaurants", "Commercial refrigeration repair quotes for Branson properties",
                        ["Resorts, showrooms, and restaurants in Branson run ice and cold storage through long guest days."],
                        [("Hospitality equipment that cannot wait", ["Guest ice, banquet kitchens, and back-of-house walk-ins all fail in public view."])]),
             quote_417("/branson-commercial-refrigeration-repair", "Branson")),
        page(REF417, "/417-refrigeration/nixa-ozark-commercial-refrigeration/",
             "Nixa, Ozark & Republic Commercial Refrigeration Quotes | 417 Commercial Refrigeration",
             "Commercial refrigeration and ice machine quote matching for Nixa, Ozark, Republic, and Christian County.",
             prose_page("Nixa, Ozark, Republic & Christian County", "Commercial refrigeration quotes for south-metro kitchens",
                        ["Nixa, Ozark, and Republic kitchens sit close to Springfield, but a down walk-in still needs a technician who will cover Christian County."],
                        [("Local coverage", ["Choose Nixa or Ozark on the form, or note Republic in the issue description and select Other 417 if needed."])]),
             quote_417("/nixa-ozark-commercial-refrigeration", "Nixa")),
        page(REF417, "/417-refrigeration/cost-guide/",
             "SW Missouri Commercial Refrigeration & Ice Machine Repair Cost Guide",
             "Typical diagnostic, repair, descaling, and after-hours cost ranges for commercial refrigeration and ice machines in Springfield and southwest Missouri.",
             prose_page("Transparent planning ranges", "SW Missouri commercial refrigeration and ice machine cost guide",
                        ["These figures are typical industry estimates, not quotes from this matching service. Final price depends on diagnosis, parts, refrigerant type, and after-hours timing."],
                        [("Diagnostic and trip fees", ["Standard diagnostic $75–$250. After-hours or weekend diagnostic $150–$350+."]),
                         ("Common repairs", ["Evaporator fan motor $280–$700. Walk-in compressor $1,800–$6,500. Ice machine cleaning and descaling is quoted after the technician sees the machine."])]),
             quote_417("/cost-guide")),
        page(REF417, "/417-refrigeration/contractors/",
             "For Local Refrigeration Technicians & Service Companies | 417 Commercial Refrigeration",
             "Partner with 417 Commercial Refrigeration lead matching for commercial refrigeration and ice machine technicians.",
             prose_page("417 technician partners", "For local refrigeration technicians and service companies",
                        ["This matching service collects commercial refrigeration and ice machine requests from kitchens in Springfield, Nixa, Ozark, Branson, Joplin, and nearby 417 communities."],
                        [("How exclusive local routing works", ["Kitchen operators submit one request with city, equipment, and urgency. The goal is to route that request to a local commercial technician covering that part of the 417."])]),
             partner_417(), cta_href="/417-refrigeration/contractors/#quote", cta_label="Partner inquiry"),
    ]

    en_href = f"{BASE}/rgv-crane-rental/"
    es_href = f"{BASE}/rgv-crane-rental/es/"
    rgv_hreflang = [("en", en_href), ("es", es_href), ("x-default", en_href)]

    pages += [
        page(RGV, "/rgv-crane-rental/",
             "Operated Crane Rental & Heavy Rigging Quotes | Brownsville & RGV",
             RGV["description"],
             prose_page("Brownsville · Port · Starbase · Mid-Valley",
                        "Operated crane rental and heavy rigging quotes for the Rio Grande Valley",
                        ["Independent matching for contractors, site supers, plant managers, and builders who need an NCCCO-certified operator and the right crane class."],
                        [("Coverage",
                          ['<a href="/rgv-crane-rental/brownsville-crane-rental/">Brownsville and the Port of Brownsville</a>',
                           '<a href="/rgv-crane-rental/starbase-port-heavy-rigging/">Starbase, SH 4, and port heavy rigging</a>',
                           '<a href="/rgv-crane-rental/harlingen-mcallen-crane-rental/">Harlingen, McAllen, Pharr, and Edinburg</a>',
                           '<a href="/rgv-crane-rental/boom-truck-hvac-lifts/">Boom truck and HVAC lifts</a>',
                           '<a href="/rgv-crane-rental/es/">Versión en español</a>'])]),
             rgv_quote("en"), hreflang=rgv_hreflang, lang_switch=("/rgv-crane-rental/es/", "Español")),
        page(RGV, "/rgv-crane-rental/brownsville-crane-rental/",
             "Brownsville & Port of Brownsville Operated Crane Rental | RGV Crane & Heavy Rigging",
             "Operated crane rental quotes for Brownsville and the Port of Brownsville.",
             prose_page("Brownsville, TX", "Brownsville and Port of Brownsville operated crane rental",
                        ["Site supers and plant managers in Brownsville usually need a crane that can work around port traffic, industrial yards, and commercial builds."],
                        [("Industrial lifts and steel erection", ["Share piece weights, pick radius, and whether the crane can set up inside the fence line or must work from the street."]),
                         ("Port and shipyard staging", ["Operators quoting port work need the terminal or yard name, cargo description, and whether the lift is a single pick or a staging sequence."])]),
             rgv_quote("en", "Brownsville"), hreflang=rgv_hreflang, lang_switch=("/rgv-crane-rental/es/", "Español")),
        page(RGV, "/rgv-crane-rental/starbase-port-heavy-rigging/",
             "Starbase, SH 4 & Port of Brownsville Heavy Rigging | RGV Crane & Heavy Rigging",
             "Heavy rigging, machinery moving, and multi-day crane support for the Port of Brownsville and SH 4 / Starbase corridor.",
             prose_page("Port of Brownsville · SH 4 · Starbase", "Heavy rigging and multi-day crane support for the port and Starbase corridor",
                        ["Industrial yards east of Brownsville and along SH 4 often need more than a one-hour taxi pick."],
                        [("SH 4 / Starbase corridor constraints", ["Access, escorts, and site security can dominate the schedule. Give the gate or mile-marker context and trailer length."])]),
             rgv_quote("en", "Starbase / SH 4", "Heavy Rigging / Machinery Moving"), hreflang=rgv_hreflang, lang_switch=("/rgv-crane-rental/es/", "Español")),
        page(RGV, "/rgv-crane-rental/harlingen-mcallen-crane-rental/",
             "Harlingen, McAllen & Pharr Crane Rental and Boom Truck Service | RGV Crane & Heavy Rigging",
             "Mid-Valley operated crane rental and boom truck service for Harlingen, Pharr, McAllen, and Edinburg.",
             prose_page("Harlingen · Pharr · McAllen · Edinburg", "Mid-Valley crane rental and boom truck service",
                        ["Harlingen, McAllen, Pharr, and Edinburg commercial work is often a rooftop unit, a generator set, a precast piece, or a short steel pick."],
                        [("Edinburg and nearby sites", ["Edinburg jobs use the McAllen / Pharr location option unless the site is better described as Other RGV."])]),
             rgv_quote("en", "McAllen / Pharr"), hreflang=rgv_hreflang, lang_switch=("/rgv-crane-rental/es/", "Español")),
        page(RGV, "/rgv-crane-rental/boom-truck-hvac-lifts/",
             "Boom Truck & Taxi Crane HVAC Lifts in the Rio Grande Valley | RGV Crane & Heavy Rigging",
             "Boom truck and taxi-crane quotes for commercial HVAC units, chillers, transformers, signage, and trusses in the RGV.",
             prose_page("Boom truck · taxi crane", "Boom truck and taxi-crane service for HVAC and commercial picks",
                        ["A boom truck or taxi crane with a certified operator can set rooftop units, chillers, transformers, signs, and light trusses when the radius, weight, and setup space fit the chart."],
                        [("When a boom truck is the wrong tool", ["Long radius, heavy steel, or soft ground can push the job to a hydraulic truck crane or rough-terrain unit."])]),
             rgv_quote("en", "", "Boom Truck / HVAC Lift"), hreflang=rgv_hreflang, lang_switch=("/rgv-crane-rental/es/", "Español")),
        page(RGV, "/rgv-crane-rental/cost-guide/",
             "2026 Rio Grande Valley Crane Rental & Rigging Cost Guide | RGV Crane & Heavy Rigging",
             "Practical 2026 RGV crane rental benchmarks: operated hourly rates $155–$595/hr and full-day lifts $2,000–$5,000+.",
             prose_page("2026 planning guide", "Rio Grande Valley crane rental and rigging cost guide",
                        ["These are practical 2026 planning ranges for operated crane work in the RGV. They are not quotes."],
                        [("Hourly and daily bands", ["Operated hourly crane time $155–$595. Full-day operated lift $2,000–$5,000+. Many jobs carry a 4-hour minimum."])]),
             rgv_quote("en"), hreflang=rgv_hreflang, lang_switch=("/rgv-crane-rental/es/", "Español")),
        page(RGV, "/rgv-crane-rental/contractors/",
             "For RGV Crane & Rigging Operators | RGV Crane & Heavy Rigging",
             "Independent Rio Grande Valley crane companies and rigging crews can inquire about pre-qualified job-site lift requests.",
             prose_page("Operator partners", "For RGV crane and rigging operators",
                        ["This page is for independent crane companies and heavy rigging crews that already work Brownsville, the port, Starbase / SH 4, Harlingen, McAllen, Pharr, or elsewhere in the Valley."],
                        [("NCCCO and insurance", ["Matching is aimed at operators who can document certified operators and the insurance a commercial or industrial customer will ask for."])]),
             rgv_partner(), hreflang=rgv_hreflang, lang_switch=("/rgv-crane-rental/es/", "Español"),
             cta_href="/rgv-crane-rental/contractors/#quote", cta_label="Partner inquiry"),
        page(RGV, "/rgv-crane-rental/es/",
             "Renta de Grúas y Maniobras Pesadas en Brownsville y el Valle del Río Grande | RGV Crane & Heavy Rigging",
             "Solicite cotizaciones de renta de grúa con operador y maniobras pesadas en Brownsville, el Puerto de Brownsville, Starbase/SH 4, Harlingen, McAllen y Pharr.",
             prose_page("Brownsville · Puerto · Starbase · Valle Medio",
                        "Renta de grúas y maniobras pesadas en Brownsville y el Valle del Río Grande",
                        ["RGV Crane & Heavy Rigging es un servicio independiente que conecta a contratistas del Valle con operadores de grúa certificados NCCCO y cuadrillas de maniobras pesadas. No somos dueños de grúas."],
                        [("Tipos de grúa e izaje", ["Camiones grúa, grúas hidráulicas, todo terreno, maniobras pesadas e HVAC en azotea."]),
                         ("Cómo funciona el enlace", ["Envíe los datos del izaje. Operadores independientes revisan la solicitud. Recibe un número de referencia."])]),
             rgv_quote("es"),
             faqs=[
                 ("¿Este sitio es dueño de grúas?", "No. Es un servicio independiente de enlace con operadores certificados NCCCO y cuadrillas locales."),
                 ("¿Qué zonas cubre?", "Brownsville, el Puerto de Brownsville, Starbase / SH 4, Harlingen, McAllen, Pharr y el resto del Valle."),
                 ("¿Cómo recibo un número de referencia?", "Envíe el formulario. La confirmación muestra el número de referencia."),
             ],
             lang="es", hreflang=rgv_hreflang, lang_switch=("/rgv-crane-rental/", "English"),
             cta_label="Solicitar cotización"),
    ]
    RGV_ES_SITE = dict(RGV)
    RGV_ES_SITE["name"] = "RGV Crane & Heavy Rigging"
    RGV_ES_SITE["tagline"] = "Enlace independiente de grúas operadas"
    RGV_ES_SITE["cta"] = "Solicitar cotización"
    RGV_ES_SITE["footer"] = "Servicio independiente de enlace para solicitudes de grúa y maniobras en el Valle del Río Grande. Este sitio no es dueño de grúas."
    RGV_ES_SITE["home_path"] = "/rgv-crane-rental/es/"
    RGV_ES_SITE["nav"] = [
        ("/rgv-crane-rental/es/", "Inicio"),
        ("/rgv-crane-rental/cost-guide/", "Guía de costos"),
        ("/rgv-crane-rental/contractors/", "Operadores"),
    ]

    pages += [
        page(AMARILLO, "/amarillo-crane-rental/",
             "Operated Crane Rental & Heavy Rigging Quotes | Panhandle Crane & Rigging",
             AMARILLO["description"],
             prose_page("Texas Panhandle · operated crane quotes", "Get a crane and rigging quote for the job in front of you",
                        ["Panhandle Crane & Rigging matches general contractors, data-center and industrial site supers, commercial HVAC contractors, and ag/wind builders with independent NCCCO-certified operators."],
                        [("Coverage",
                          ['<a href="/amarillo-crane-rental/amarillo-crane-rental/">Amarillo and Canyon</a> commercial builds.',
                           '<a href="/amarillo-crane-rental/panhandle-data-center-industrial-lifts/">Claude and Carson County</a> data-center and industrial lifts.',
                           '<a href="/amarillo-crane-rental/boom-truck-hvac-lifts-amarillo/">Amarillo boom truck and HVAC lifts</a>.',
                           '<a href="/amarillo-crane-rental/borger-dumas-pampa-crane-service/">Borger, Dumas, Pampa, and regional sites</a>.'])]),
             amarillo_quote()),
        page(AMARILLO, "/amarillo-crane-rental/amarillo-crane-rental/",
             "Amarillo & Canyon Operated Crane Rental | Panhandle Crane & Rigging",
             "Operated crane rental quotes for Amarillo and Canyon: commercial steel erection, precast, chillers, generators, and multi-day project rentals.",
             prose_page("Amarillo · Canyon", "Operated crane rental for Amarillo and Canyon",
                        ["Commercial supers in Amarillo and Canyon use this page to request operated crane quotes for steel, precast, mechanical sets, and multi-day project coverage."],
                        [("Chillers, generators, and mechanical sets", ["Include unit weight, roof height, and whether a spreader bar or rigging crew is already on the job."])]),
             amarillo_quote("Amarillo")),
        page(AMARILLO, "/amarillo-crane-rental/panhandle-data-center-industrial-lifts/",
             "Panhandle Data-Center & Industrial Crane Lifts | Panhandle Crane & Rigging",
             "Heavy crane rental and multi-day rigging support for Texas Panhandle data-center campuses around Claude, Armstrong and Carson County.",
             prose_page("Claude · Armstrong County · Carson County", "Heavy crane rental for Panhandle data-center and industrial lifts",
                        ["Campus and plant work around Claude is rarely a one-hour taxi pick. This intake is for site supers who need operated heavy cranes and multi-day rigging support."],
                        [("Substations and industrial facilities", ["Transformer sets, switchgear, and plant machinery often combine a crane with a rigging crew."])]),
             amarillo_quote("Claude / Armstrong County", "Multi-Day Industrial / Data-Center Lift")),
        page(AMARILLO, "/amarillo-crane-rental/boom-truck-hvac-lifts-amarillo/",
             "Boom Truck & HVAC Rooftop Lifts in Amarillo | Panhandle Crane & Rigging",
             "Boom truck and taxi-crane quote matching for Amarillo commercial HVAC rooftop units, transformers, signage, trusses, and half-day picks.",
             prose_page("Amarillo commercial HVAC · half-day picks", "Boom truck and taxi-crane lifts for Amarillo rooftops",
                        ["Commercial HVAC contractors and facility supers use this page when a rooftop unit, transformer, sign, or truss needs a boom truck or taxi crane."],
                        [("Half-day picks", ["Many boom-truck jobs still carry a minimum. Put the target date, site contact, and whether the crew needs to wait on other trades."])]),
             amarillo_quote("Amarillo", "Boom Truck / HVAC Lift")),
        page(AMARILLO, "/amarillo-crane-rental/borger-dumas-pampa-crane-service/",
             "Borger, Dumas & Pampa Crane Service | Panhandle Crane & Rigging",
             "Regional crane rental and industrial rigging quote matching for Borger, Dumas, Pampa, Hereford, and surrounding Texas Panhandle job sites.",
             prose_page("Borger · Dumas · Pampa · Hereford", "Regional crane rental and industrial rigging",
                        ["Plant, energy, ag, and municipal work outside Amarillo still needs operated cranes and rigging crews."],
                        [("Borger and Dumas industrial and energy sites", ["Note escort rules, hot-work constraints, and whether the lift is tied to a shutdown window."])]),
             amarillo_quote("Borger")),
        page(AMARILLO, "/amarillo-crane-rental/cost-guide/",
             "2026 Amarillo & Texas Panhandle Crane Rental Cost Guide | Panhandle Crane & Rigging",
             "Practical 2026 planning guide for Amarillo and Texas Panhandle operated crane rental.",
             prose_page("2026 planning guide · not a quote", "Amarillo and Texas Panhandle crane rental cost guide",
                        ["These figures are practical 2026 planning benchmarks. Independent operators set the actual number after they see the lift."],
                        [("Operated hourly", ["$155–$595/hr typical operated hourly benchmarks."]),
                         ("Full-day lifts and minimums", ["A full day on site often lands around $2,000–$5,000+. Many Panhandle operators price a 4-hour minimum."])]),
             amarillo_quote()),
        page(AMARILLO, "/amarillo-crane-rental/contractors/",
             "For Panhandle Crane & Rigging Operators | Panhandle Crane & Rigging",
             "Local crane companies and rigging crews can inquire about receiving pre-qualified Panhandle lift requests.",
             prose_page("For Panhandle Crane & Rigging operators", "Receive pre-qualified Panhandle lift requests",
                        ["This page is for independent crane companies and heavy rigging crews that already work Amarillo, Claude, Canyon, Borger, Dumas, Pampa, and the rest of the Texas Panhandle."],
                        [("How matching works for operators", ["Contractors submit lift details through the public intake form. Matching looks for independent operators whose equipment and coverage fit that request."])]),
             amarillo_partner(), cta_href="/amarillo-crane-rental/contractors/#quote", cta_label="Partner inquiry"),
    ]

    site_for = {
        "orange-beach-seawall": ORANGE,
        "coastal-bend-seawall": COASTAL,
        "417-refrigeration": REF417,
        "rgv-crane-rental": RGV,
        "amarillo-crane-rental": AMARILLO,
    }

    urls = [f"{BASE}/"]
    site_urls = {slug: [] for slug in site_for}

    for rec in pages:
        slug = rec["path"].strip("/").split("/")[0]
        site = RGV_ES_SITE if rec["path"] == "/rgv-crane-rental/es/" else site_for[slug]
        rel = rec["path"].lstrip("/")
        out = ROOT / rel / "index.html" if rec["path"].endswith("/") else ROOT / rel / "index.html"
        # path always ends with slash in this generator
        write(out, render_page(site, rec))
        urls.append(rec["canonical"])
        site_urls[slug].append(rec["canonical"])

    for slug, surls in site_urls.items():
        write(ROOT / slug / "sitemap.xml", sitemap(surls))
        write(ROOT / slug / "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/{slug}/sitemap.xml\n")

    write(ROOT / "sitemap.xml", sitemap(urls))

    hub = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Regional Quote Matching Sites | Blaneware</title>
  <meta name="description" content="Independent local quote-matching sites for seawall repair, commercial refrigeration, and operated crane rental.">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{BASE}/">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/assets/site.css">
  <script type="application/ld+json">{json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "name": "Blaneware regional quote matching", "url": f"{BASE}/"},
            {"@type": "Service", "name": "Local lead-generation quote matching", "areaServed": ["Alabama Gulf Coast", "Texas Coastal Bend", "Southwest Missouri", "Rio Grande Valley", "Texas Panhandle"], "url": f"{BASE}/"},
        ],
    }, ensure_ascii=False)}</script>
</head>
<body>
  <a class="skip" href="#content">Skip to content</a>
  <header class="site-header"><div class="wrap header-row"><a class="brand" href="/"><strong>Blaneware regional sites</strong><span>Independent quote matching</span></a></div></header>
  <main id="content">
    <section class="hub-hero wrap">
      <p class="kicker">Google-indexable local lead generation</p>
      <h1>Five regional quote-matching sites</h1>
      <p class="lede">Each site collects a structured request and routes it to independent local contractors. These pages are not contractor storefronts.</p>
    </section>
    <section class="wrap hub-grid">
      <a class="card hub-card" href="/orange-beach-seawall/"><h2>Orange Beach &amp; Gulf Shores Seawall</h2><p>Seawall and bulkhead quotes for Orange Beach, Gulf Shores, Ono Island, and Baldwin County.</p></a>
      <a class="card hub-card" href="/coastal-bend-seawall/"><h2>Coastal Bend Seawall &amp; Bulkhead</h2><p>Corpus Christi, Rockport, Port Aransas, and Padre Island shoreline quotes.</p></a>
      <a class="card hub-card" href="/417-refrigeration/"><h2>417 Commercial Refrigeration</h2><p>Walk-in cooler, freezer, and ice machine quotes for Springfield, Nixa, Ozark, Branson, and Joplin.</p></a>
      <a class="card hub-card" href="/rgv-crane-rental/"><h2>RGV Crane &amp; Heavy Rigging</h2><p>Operated crane and rigging quotes for Brownsville, McAllen, Harlingen, and Edinburg. <span>También en español.</span></p></a>
      <a class="card hub-card" href="/amarillo-crane-rental/"><h2>Panhandle Crane &amp; Rigging</h2><p>Operated crane rental quotes for Amarillo, Lubbock, Borger, and Canyon.</p></a>
    </section>
  </main>
  <footer class="site-footer"><div class="wrap"><p>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></p></div></footer>
</body>
</html>
"""
    write(ROOT / "index.html", hub)
    write(ROOT / "404.html", f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found</title><meta name="robots" content="index, follow">
<link rel="canonical" href="{BASE}/"><link rel="stylesheet" href="/assets/site.css"></head>
<body><main class="wrap section"><h1>That page is not here</h1><p><a href="/">Return to the regional site directory</a>.</p></main></body></html>
""")
    print(f"Wrote {len(pages)} site pages + hub")


if __name__ == "__main__":
    build()
