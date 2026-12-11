"""Render the review site. Requires Python 3.9+ and its standard library."""
import json
import os
import re
import shutil
from functools import lru_cache
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SITE = json.loads((ROOT / "data/site.json").read_text())
RECORDS = [json.loads(path.read_text()) for path in sorted((ROOT / "content").glob("*/*.json"))]
RECORDS.sort(key=lambda record: (record.get("order", 9999), record["title"]))
for record in RECORDS:
    if not re.fullmatch(r"[a-z0-9_-]+(?:/[a-z0-9_-]+)*", record["slug"]):
        raise ValueError(f"Invalid page slug: {record['slug']}")
if len({r["slug"] for r in RECORDS}) != len(RECORDS):
    raise ValueError("Two content records share a page slug.")
BY_TYPE = {kind: [r for r in RECORDS if r["type"] == kind] for kind in ("person", "case", "insight", "service", "page")}
BY_SLUG = {r["slug"]: r for r in RECORDS}
COLLECTIONS = {
    "services": ("service", "Our services", "Advisory services", "Explore financial, operational, and leadership support for middle market organizations."),
    "about/team": ("person", "The firm", "Our people", "Meet the executives, operators, and advisors behind our work."),
    "case-studies": ("case", "Our work", "Case studies", "Explore the situations our advisors have helped clients navigate and the results of their work."),
    "blog": ("insight", "Perspectives", "News & insights", "Perspectives on corporate restructuring, operations, and the issues facing middle market leaders.")
}
TYPE_HOME = {v[0]: k for k, v in COLLECTIONS.items()}
CUSTOM = {"", "about", "contact", *COLLECTIONS.keys()}
ROUTES = CUSTOM | set(BY_SLUG)
LAYOUT = Template((ROOT / "templates/layout.html").read_text())
E = escape


def route(slug):
    return "@@" + (slug.strip("/") + "/" if slug.strip("/") else "") + "index.html"


def link(label, slug, cls="text-link"):
    return f'<a class="{cls}" href="{route(slug)}">{E(label)}</a>'


@lru_cache(maxsize=None)
def template(filename):
    return Template((ROOT / "templates" / filename).read_text())


def render_template(filename, **values):
    return template(filename).substitute(values)


def nav(slug):
    anchors = []
    for label, path in SITE["navigation"]:
        current = ' aria-current="page"' if path == slug else ""
        anchors.append(f'<a href="{route(path)}"{current}>{E(label)}</a>')
    return "".join(anchors)


def page(slug, title, description, main):
    footer = [("The firm", "about"), ("Our people", "about/team"), ("Careers", "about/career-opportunities"), ("Contact", "contact")]
    links = "".join(link(label, path) if path in ROUTES else f'<a href="https://harneypartners.com/{path}/">{label}</a>' for label, path in footer)
    logo = DIST / "assets/images/wordmark.webp"
    wordmark = '<img src="@@assets/images/wordmark.webp" alt="Harney Partners">' if logo.exists() else '<span class="brand-type">Harney<small>PARTNERS</small></span>'
    html = LAYOUT.substitute(title=E(title), description=E(description), nav=nav(slug), main=main, wordmark=wordmark, footer_links=links)
    target = DIST / slug / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    relative = os.path.relpath(DIST, target.parent).replace(os.sep, "/") + "/"
    target.write_text(html.replace("@@", relative), encoding="utf-8")


def section(kicker, title, introduction, content):
    intro = f'<p class="lede">{E(introduction)}</p>' if introduction else ""
    return render_template("section.html", kicker=E(kicker), heading=E(title), intro=intro, content=content)


def portrait_path(record):
    filename = record["slug"].split("/")[-1] + ".webp"
    asset = "assets/images/people/" + filename
    return "@@" + asset if (DIST / asset).is_file() else record.get("image")


def card(r, short=False):
    category = r.get("category") or r.get("role") or {"insight":"Insight","case":"Case study","service":"Service","person":"Advisor"}.get(r["type"], "The firm")
    label = r.get("role") or category
    summary = "" if short else f'<p>{E(r.get("excerpt", ""))}</p>'
    dest = f'<a href="{E(r["source"])}">{E(r["title"])}</a>' if r.get("external") else link(r["title"], r["slug"], "")
    keywords = ""
    if r["type"] == "case":
        keywords = ' data-keywords="' + E(re.sub(r"<[^>]+>", " ", r["body"])) + '"'
    portrait = ""
    if r["type"] == "person" and portrait_path(r):
        portrait = f'<img class="team-photo" src="{E(portrait_path(r))}" alt="" loading="lazy">'
    stamp = r.get("date")
    if stamp:
        label = label + " · " + stamp
    if r.get("external"):
        label += " · Original publication"
    return render_template("card.html", category=E(category), label=E(label),
                           destination=dest, summary=summary, portrait=portrait, keywords=keywords)


def service_directory():
    rows = [render_template("service-row.html", url=route(r["slug"]), situation=E(r["situation"]),
                            title=E(r["title"])) for r in BY_TYPE["service"]]
    intro = "Choose the situation closest to yours to explore how our advisors can help."
    content = render_template("service-directory.html", services="".join(rows))
    page("services", "Advisory services", intro, section("Advisory services", "What brings you here?", intro, content))


def service_page(r):
    evidence = []
    if r.get("example"):
        case = BY_SLUG[r["example"]]
        evidence.append('<div><p class="kicker">An engagement to explore</p><h2>'
                        + link(case["title"], case["slug"], "case-title") + '</h2><p>'
                        + E(case["excerpt"]) + '</p>' + link("Read the case study", case["slug"]) + '</div>')
    for slug in r.get("additional_examples", []):
        case = BY_SLUG[slug]
        evidence.append('<div><p class="kicker">Related engagement</p>' + link(case["brief_link"], slug) + '</div>')
    if r.get("advisor"):
        person = BY_SLUG[r["advisor"]]
        photo = portrait_path(person)
        portrait = f'<img src="{E(photo)}" alt="" loading="lazy">' if photo else ""
        evidence.append('<div><p class="kicker">An advisor in this field</p><div class="advisor-mini">'
                        + portrait + '<div>' + link(person["title"], person["slug"])
                        + '<p>' + E(person["role"]) + '</p></div></div></div>')
    if not evidence:
        evidence.append('<div><p class="kicker">Investment banking affiliate</p><h2>Harney Capital</h2>'
                        '<p>Explore the affiliate’s transaction advisory team and services.</p>'
                        '<a class="text-link" href="https://harneycapital.com/">Meet Harney Capital</a></div>')
    body = render_template("service-page.html", title=E(r["title"]), excerpt=E(r["excerpt"]),
                           body=r["body"], evidence="".join(evidence), contact=contact_band())
    page(r["slug"], r["title"], r["excerpt"], body)


def profile_page(r):
    photo = portrait_path(r)
    portrait = f'<img class="profile-photo" src="{E(photo)}" alt="{E(r["title"])}">' if photo else ""
    actions = []
    if r.get("email"):
        actions.append(f'<a class="button" href="mailto:{E(r["email"])}">Email {E(r["title"].split()[0])}</a>')
    if r.get("phone"):
        digits = re.sub(r"\D", "", r["phone"])
        telephone = "+1" + digits if len(digits) == 10 else digits
        actions.append(f'<a class="text-link" href="tel:{telephone}">{E(r["phone"])}</a>')
    if not actions:
        actions.append(link("Contact the firm", "contact", "button"))
    # Preserve additional bio content while showing the summary only once.
    details = r["body"].removeprefix("<p>" + E(r["excerpt"], quote=False) + "</p>")
    details = details.removeprefix("<p>" + r["excerpt"] + "</p>")
    if not details.strip():
        details = '<h2>Professional background</h2><p>Find the advisor’s full biography on the firm’s website.</p>'
    body = render_template("profile.html", name=E(r["title"]), role=E(r["role"]),
                           excerpt=E(r["excerpt"]), portrait=portrait, actions="".join(actions),
                           details=details, source=E(r["source"]))
    page(r["slug"], r["title"], r["excerpt"], body)


def collection(slug):
    kind, label, title, intro = COLLECTIONS[slug]
    if kind == "service":
        return service_directory()
    records = list(BY_TYPE[kind])
    if kind == "insight":
        archive = ROOT / "content/archive.json"
        if archive.exists():
            seen = {r["source"].rstrip("/") for r in records}
            for item in json.loads(archive.read_text()):
                source = item.get("source") or item.get("url")
                if source and source.rstrip("/") not in seen:
                    records.append({**item, "source":source, "external":True, "type":"insight"})
                    seen.add(source.rstrip("/"))
    categories = sorted({r.get("category", "") for r in records} - {""})
    options = "".join(f'<option>{E(c)}</option>' for c in categories)
    filter_name = {"case":"Industry", "person":"Team", "insight":"Publication type"}.get(kind, "Category")
    all_options = {"case":"All industries", "person":"All teams", "insight":"All publications"}.get(kind, "All categories")
    select = f'<label>{filter_name}<select data-filter><option value="">{all_options}</option>{options}</select></label>' if len(categories) > 1 else ""
    controls = f'<div class="controls" data-controls hidden><label>Search {E(title.lower())}<input type="search" data-search placeholder="Enter a keyword"></label>{select}<small data-count aria-live="polite"></small></div>' if len(records) > 7 else ""
    rows = "".join(card(r) for r in records)
    extra = ""
    if kind == "case":
        extra = '<p class="margin-top">Some engagements were undertaken by advisors before they joined Harney Partners.</p>'
    if kind == "insight":
        extra = '<p class="margin-top"><a class="text-link" href="https://harneypartners.com/blog/">Explore the firm’s full publication archive</a></p>'
    related = ""
    if kind == "case":
        related = "".join(link(r["title"],r["slug"]) for r in BY_TYPE["page"] if r["slug"].startswith("case-studies/"))
    if kind == "insight":
        related = "".join(link(r["title"],r["slug"]) for r in BY_TYPE["page"] if r["slug"].startswith(("blog/","category/","content_type/")))
    if related:
        related = '<nav class="directory-links" aria-label="Related pages">' + related + '</nav>'
    content = f'{related}{controls}<div class="entry-grid">{rows}</div><p hidden data-empty>No matching entries. Try a different search or category.</p>{extra}'
    if kind == "case":
        featured = next((r for r in records if r.get("feature")), None)
        if featured:
            feature = {k:E(v) for k,v in featured["feature"].items()}
            content = render_template("case-feature.html", title=E(featured["title"]),
                                      url=route(featured["slug"]), **feature) + content
    page(slug, title, intro, section(label, title, intro, content))


def contact_band():
    return '<section class="contact-band"><div class="wrap"><h2>Talk with an advisor.</h2>' + link("Contact our team","contact","button") + '</div></section>'


def homepage():
    services = BY_TYPE["service"]
    preferred = ("turnaround", "bankruptcy", "fiduciary", "interim", "process", "forensic", "investment")
    services = sorted(services, key=lambda r: next((n for n, term in enumerate(preferred) if term in r["title"].lower()), 99))
    practices = "".join(f'<details><summary>{E(r["title"])}</summary><div><p>{E(r["excerpt"])}</p>{link("Explore this service", r["slug"])}</div></details>' for r in services)
    leaders = []
    for advisor in BY_TYPE["person"]:
        if advisor.get("category") == "Executive Team":
            url = route(advisor["slug"])
            name = advisor["title"].split(",")[0]
            leaders.append(render_template("leader.html", url=url, photo=E(portrait_path(advisor)),
                                            name=E(name), role=E(advisor["role"])))
    case_slug = "case-study/arandell"
    case_link = route(case_slug) if case_slug in ROUTES else "https://harneypartners.com/case-study/arandell/"
    selected_briefs = []
    for slug in SITE["selected_briefs"]:
        case = BY_SLUG[slug]
        selected_briefs.append('<a href="' + route(slug) + '"><span class="kicker">' + E(case["category"])
                               + '</span><span class="brief-label">' + E(case["brief_link"]) + '</span></a>')
    main = render_template("home.html", selected_briefs="".join(selected_briefs), headline_a=E(SITE["headline"][0]), headline_b=E(SITE["headline"][1]), intro=E(SITE["introduction"]), practice_heading=E(SITE["practice_heading"]), practice_intro=E(SITE["practice_intro"]), practices=practices, case_link=case_link, leaders="".join(leaders), insights="".join(card(r, True) for r in BY_TYPE["insight"][:3]), contact_band=contact_band())
    page("", "Independent corporate advisory", SITE["introduction"], main)


def engagement_brief(case, service):
    advisor = BY_SLUG[service["advisor"]]
    photo = portrait_path(advisor)
    actions = []
    if advisor.get("email"):
        actions.append(f'<a class="button" href="mailto:{E(advisor["email"])}">Email {E(advisor["title"].split()[0])}</a>')
    if advisor.get("phone"):
        digits = re.sub(r"\D", "", advisor["phone"])
        number = "+1" + digits if len(digits) == 10 else digits
        actions.append(f'<a class="text-link" href="tel:{number}">{E(advisor["phone"])}</a>')
    html = render_template("engagement-brief.html", headline=E(case["brief_headline"]),
                           category=E(case["category"]), client=E(case["title"]), body=case["body"],
                           source=E(case["source"]), practice=link(service["title"], service["slug"], "case-title"),
                           advisor=E(advisor["title"]), role=E(advisor["role"]), actions="".join(actions),
                           profile=link("Read the advisor’s profile", advisor["slug"]),
                           photo=f'<img src="{E(photo)}" alt="">' if photo else "")
    page(case["slug"], case["brief_headline"], case["excerpt"], html)


def article(r):
    kind = r["type"]
    parent = TYPE_HOME.get(kind, "about")
    parent_title = COLLECTIONS[parent][2] if parent in COLLECTIONS else "The firm"
    label = r.get("role") or r.get("category") or {"case":"Case study","service":"Advisory service","insight":"Insight","page":"The firm","person":"Our people"}[kind]
    aside = ""
    if kind == "person":
        return profile_page(r)
    if kind == "service":
        return service_page(r)
    if kind == "case":
        for service in BY_TYPE["service"]:
            if r["slug"] in [service.get("example"), *service.get("additional_examples", [])]:
                if r.get("brief_headline"):
                    return engagement_brief(r, service)
                aside += link(service["title"], service["slug"])
                aside += link("Discuss a similar situation", "contact", "button")
    if kind == "case" and "automotive" in r["slug"]:
        aside += '<img src="@@assets/images/automotive.webp" alt="Illustrative metal foundry" loading="lazy">'
    aside += link("Back to " + parent_title.lower(), parent)
    source_label = {"insight":"Read the original publication","person":"Full profile at Harney Partners","case":"Original case study"}.get(kind,"View on the firm’s website")
    aside += f'<a href="{E(r["source"])}">{source_label}</a>'
    content = render_template("detail.html", body=r["body"] or "<p>"+E(r["excerpt"])+"</p>",
                              section_name=E(parent_title), related=aside)
    if kind == "insight":
        byline = " · ".join(str(v) for v in (r.get("date"), r.get("author")) if v)
    else:
        byline = ""
    page(r["slug"],r["title"],r["excerpt"],section(label,r["title"],byline,content))


def about():
    record = BY_SLUG["about"]
    intro = record["excerpt"]
    body = '<div class="article-grid"><article class="prose"><img class="about-image" src="@@assets/images/architecture.webp" alt="Chicago office towers" loading="lazy">'
    body += record["body"] + '</article><aside class="aside"><span class="kicker">Explore the firm</span>'
    body += link("Meet our people","about/team") + link("Explore services","services") + link("See client engagements","case-studies")
    for r in BY_TYPE["page"]:
        if r["slug"].startswith("about/") and r["slug"] not in CUSTOM:
            body += link(r["title"],r["slug"])
    body += '</aside></div>'
    page("about","About the firm",intro,section("About Harney Partners","An independent perspective.",intro,body) + contact_band())


def contact():
    offices = []
    for office in json.loads((ROOT / "content/offices.json").read_text()):
        city, phone = office["city"], office.get("phone")
        address, locality = ", ".join(office["address"][:-1]), office["address"][-1]
        maps = "https://www.google.com/maps/search/?api=1&query=" + quote(address + ", " + locality)
        telephone = f'<p><a href="tel:+1{phone.replace("-","")}">{phone}</a></p>' if phone else ""
        offices.append(render_template("office.html", city=E(city), address=E(address),
                                      locality=E(locality), telephone=telephone, maps=E(maps)))
    advisor_rows = []
    for practice in BY_TYPE["service"]:
        if not practice.get("advisor"):
            continue
        advisor = BY_SLUG[practice["advisor"]]
        channels = [link("Advisor profile", advisor["slug"])]
        if advisor.get("email"):
            channels.append(f'<a href="mailto:{E(advisor["email"])}">Email {E(advisor["title"].split()[0])}</a>')
        if advisor.get("phone"):
            number = re.sub(r"\D", "", advisor["phone"])
            if len(number) == 10:
                number = "+1" + number
            channels.append(f'<a href="tel:{number}">{E(advisor["phone"])}</a>')
        advisor_rows.append(render_template("contact-advisor.html", practice=E(practice["title"]),
                                           name=E(advisor["title"]), role=E(advisor["role"]),
                                           channels="".join(channels)))
    intro = "Choose a practice to find an advisor, send a general inquiry, or call a local office."
    content = render_template("contact.html", advisors="".join(advisor_rows), offices="".join(offices))
    page("contact", "Contact", intro, section("Contact", "Talk with our team.", intro, content))


def build():
    (DIST / "assets").mkdir(parents=True, exist_ok=True)
    if (ROOT / "assets/images").is_dir():
        shutil.copytree(ROOT / "assets/images", DIST / "assets/images", dirs_exist_ok=True)
    for filename in ("site.css","site.js"):
        shutil.copyfile(ROOT / "styles" / filename, DIST / "assets" / filename)
    # Delete previously generated pages so removed records leave no stale routes.
    for path in DIST.rglob("index.html"):
        path.unlink()
    for r in RECORDS:
        if r["slug"] not in CUSTOM:
            article(r)
    for slug in COLLECTIONS:
        collection(slug)
    homepage()
    about()
    contact()
    print(f"Rendered {len(list(DIST.rglob('index.html')))} pages.")


if __name__ == "__main__":
    build()
