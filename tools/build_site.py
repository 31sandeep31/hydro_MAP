"""Generate the static HTML for the Hydro Nepal site from site/data/projects.json.
Run after build_data.py:   python tools/build_site.py
"""
import json, os, re, math, html, collections, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_DIR = os.path.join(ROOT, "site")
SITE = "https://hydro.sandeepkafle.com.np"
MAIN = "https://sandeepkafle.com.np"
OWNER = "Sandeep Kafle"
NAME = "Hydro Nepal"
P = json.load(open(os.path.join(SITE_DIR, "data", "projects.json"), encoding="utf-8"))
META = json.load(open(os.path.join(SITE_DIR, "data", "meta.json"), encoding="utf-8"))
UPDATED = META["generated_at"][:10]

e = html.escape
slug = lambda s: re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", s.lower()))
purl = lambda p: f"p/{p['id']}-{slug(p['name'])}.html"
STATUS = ["Operating", "Under construction", "Survey licensed", "Government studied", "License cancelled"]
SCOL = {"Operating": "#1a9850", "Under construction": "#f59e0b", "Survey licensed": "#2b7bba",
        "Government studied": "#8e5ea2", "License cancelled": "#8b949e"}
SDESC = {
    "Operating": "has been commissioned and is listed by DoED among Nepal's operating hydropower plants",
    "Under construction": "holds a construction (generation) licence and is listed by DoED as under construction",
    "Survey licensed": "holds a survey licence, meaning the developer may carry out feasibility studies but has not yet been licensed to build",
    "Government studied": "is a site that has been studied by the Government of Nepal and is not yet licensed to a private developer",
    "License cancelled": "had its licence cancelled or lapsed according to DoED records",
}
PROVINCES = ["Koshi", "Madhesh", "Bagmati", "Gandaki", "Lumbini", "Karnali", "Sudurpashchim"]
fmt = lambda n: "–" if n is None else (f"{n:,.0f}" if n >= 100 else f"{n:.2f}".rstrip("0").rstrip("."))


def bs_to_ad(d):
    """Approximate AD year from a BS date string (Baisakh-Poush = BS-57, Magh-Chaitra = BS-56)."""
    m = re.match(r"(\d{4})-(\d{2})", d or "")
    if not m: return None
    y, mo = int(m[1]), int(m[2])
    return y - 57 if mo <= 9 else y - 56


def hav(a, b):
    r = 6371
    dl, dg = math.radians(b[0] - a[0]), math.radians(b[1] - a[1])
    x = math.sin(dl / 2) ** 2 + math.cos(math.radians(a[0])) * math.cos(math.radians(b[0])) * math.sin(dg / 2) ** 2
    return 2 * r * math.asin(math.sqrt(x))


def badge(s): return f'<span class="badge" style="--c:{SCOL[s]}">{e(s)}</span>'


# ---------------- layout ----------------
NAV = [("index.html", "Hydro Map"), ("projects.html", "Projects"), ("classification.html", "Classification"), ("about.html", "About &amp; data")]


def layout(title, desc, path, body, base="", active=None, head="", scripts="", leaflet=False, jsonld=None, h1_in_body=True):
    nav = "".join(f'<a href="{base}{h}"{" aria-current=page" if h == active else ""}>{t}</a>' for h, t in NAV)
    ll = ('<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">' if leaflet else "")
    llj = ('<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>' if leaflet else "")
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    canon = f"{SITE}/{path}" if path != "index.html" else f"{SITE}/"
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}">
<meta name="twitter:card" content="summary"><meta name="author" content="{OWNER}">
<script>try{{document.documentElement.dataset.theme=localStorage.getItem("theme")||"dark"}}catch(e){{document.documentElement.dataset.theme="dark"}}</script>
<link rel="icon" href="{base}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="{base}assets/style.css">{ll}{head}{ld}
</head><body>
<header class="site"><div class="wrap">
<a class="logo" href="{base}index.html">Hydro Nepal</a>
<div class="right"><button id="theme" type="button" aria-label="Toggle theme"></button><a class="parent" href="{MAIN}/" rel="noopener">Main site &#8599;</a></div>
<nav class="main" aria-label="Main"><a href="{MAIN}/" rel="noopener">Home</a>{nav}</nav>
</div></header>
<main><div class="wrap">
{body}
</div></main>
<footer class="site"><div class="wrap"><div class="cols">
<div><h4>{NAME}</h4>An open map and database of Nepal's hydropower projects. Part of <a href="{MAIN}/" rel="noopener">{MAIN.split('//')[1]}</a>.</div>
<div><h4>Data sources</h4>Project licences &amp; status: <a href="https://doed.gov.np/" rel="noopener nofollow">Department of Electricity Development</a>.<br>Administrative boundaries: Survey Department, Government of Nepal.</div>
<div><h4>Explore</h4><a href="{base}index.html">Interactive map</a><br><a href="{base}projects.html">All projects</a><br><a href="{base}classification.html">Classification</a><br><a href="{base}about.html">About &amp; methodology</a></div>
<div><h4>Main website</h4><a href="{MAIN}/" rel="noopener">{MAIN.split('//')[1]}</a><br>Data refreshed {UPDATED}<br>&copy; <span class="yr">2026</span> {OWNER}. Unofficial; not a government site.</div>
</div></div></footer>
<script>window.HN_BASE="{base}";</script>
{llj}<script src="{base}assets/common.js"></script>{scripts}
</body></html>"""


def filters_html(status_select=True, wide=False):
    st = ('<div><label for="f-status">Status</label><select id="f-status"><option value="">All statuses</option></select></div>' if status_select else "")
    return f"""<div class="filters{' wide' if wide else ''}">
<div><label for="f-q">Search name, river, promoter, place</label><input id="f-q" type="search" placeholder="e.g. Marsyangdi, Chilime, Dolakha"></div>
{st}
<div class="row2"><div><label for="f-class">Capacity class</label><select id="f-class"><option value="">All</option></select></div>
<div><label for="f-province">Province</label><select id="f-province"><option value="">All</option></select></div></div>
<div><label for="f-district">District</label><select id="f-district"><option value="">All districts</option></select></div>
<div class="row2"><div><label for="f-min">Min MW</label><input id="f-min" type="number" min="0" step="any" inputmode="decimal"></div>
<div><label for="f-max">Max MW</label><input id="f-max" type="number" min="0" step="any" inputmode="decimal"></div></div>
<div class="chips" id="f-chips"></div>
<button class="btn ghost" id="f-reset" type="button">Reset filters</button>
</div>"""


def tot(rows, k="mw"): return sum(p[k] or 0 for p in rows)


BUILD = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
ASSET_RE = re.compile(r'((?:src|href)="(?:\.\./)?(?:assets|data)/[^"?]+\.(?:js|css))"')


def write(path, content):
    if path.endswith(".html"):  # cache-bust unhashed assets so CDNs never serve a stale copy/404
        content = ASSET_RE.sub(lambda m: m[1] + "?v=" + BUILD + '"', content)
    full = os.path.join(SITE_DIR, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(content)


BACKLINK = f"""<div class="backlink-box">{NAME} is one of the tools and maps on <a href="{MAIN}/" rel="noopener">{MAIN.split('//')[1]}</a>. Visit the main site for more projects and contact details.</div>"""

by = collections.defaultdict(list)
for p in P: by[p["status"]].append(p)
op, uc, sv, gs, cx = (by[s] for s in STATUS)

# ---------------- embedded data (lets pages work from file:// as well as HTTP) ----------------
for nm in ("projects", "provinces", "districts"):
    raw_json = open(os.path.join(SITE_DIR, "data", nm + ".json"), encoding="utf-8").read()
    write(f"data/{nm}.js", f'window.HN_DATA=window.HN_DATA||{{}};window.HN_DATA["data/{nm}.json"]={raw_json};')
DATA_P = '<script src="data/projects.js"></script>'
DATA_ALL = DATA_P + '<script src="data/provinces.js"></script><script src="data/districts.js"></script>'

# ---------------- home ----------------
stats = "".join(f'<div class="stat" style="--c:{c}"><div class="n">{n}</div><div class="l">{l}</div></div>' for n, l, c in [
    (f"{len(P)}", "projects in the DoED lists", "#0b6e8a"),
    (f"{tot(op)/1000:.2f} GW", f"operating ({len(op)} plants)", SCOL["Operating"]),
    (f"{tot(uc)/1000:.2f} GW", f"under construction ({len(uc)})", SCOL["Under construction"]),
    (f"{tot(sv)/1000:.2f} GW", f"survey licensed ({len(sv)})", SCOL["Survey licensed"]),
])
home = f"""<p class="eyebrow">Maps &middot; Hydropower</p><h1>Nepal Hydropower Map</h1>
<p class="lead">Explore {len(P)} hydropower projects across Nepal: operating plants, projects under construction, survey-licensed sites and more. Filter by status, capacity, province, district and river, and see each project's licence area on the map.</p>
<div class="stats">{stats}</div>
<div class="mapwrap">
<aside class="side" aria-label="Filters and results">
<div id="summary" style="margin-bottom:10px">Loading…</div>
<button class="btn ghost mobile-only" id="ftoggle" type="button" aria-expanded="false" aria-controls="fbody">Filters &amp; layers</button>
<div id="fbody">
{filters_html(False)}
<div class="legend" id="legend" aria-label="Status legend"></div>
<div class="layers"><label><input type="checkbox" id="t-prov" checked> Provinces</label><label><input type="checkbox" id="t-dist"> Districts</label><label><input type="checkbox" id="t-area"> Licence areas</label></div>
</div>
<ul class="list" id="list"></ul>
</aside>
<div id="map" role="application" aria-label="Map of hydropower projects in Nepal"></div>
</div>
<p class="note">Circle size reflects installed or planned capacity. Positions are the centre of each project's licence area as published by DoED, so they are approximate. Click a project for details. <a href="about.html#method">Methodology</a>.</p>

<h2>Hydropower in Nepal</h2>
<div class="prose">
<p>Nepal's steep, snow- and monsoon-fed rivers make it one of the world's most promising hydropower countries. Commonly cited studies put the theoretical potential at around 83,000 MW, with roughly 42,000 MW considered economically feasible. Today's operating fleet is a fraction of that, which is why hundreds of survey and construction licences are active.</p>
<p>This atlas combines the licence lists published by the Department of Electricity Development (DoED) with administrative boundaries from the Survey Department, so you can see where projects sit relative to provinces and districts. Read more on the <a href="about.html">About page</a>, or see how projects break down on the <a href="classification.html">classification page</a>.</p>
<p>Start with the <a href="projects.html?status=Operating">{len(op)} operating plants</a>, the <a href="projects.html?status=Under%20construction">{len(uc)} projects under construction</a>, or the <a href="projects.html?class=Mega%20(500%2B%20MW)">largest projects (500+ MW)</a>.</p>
</div>
{BACKLINK}"""
write("index.html", layout(
    "Nepal Hydropower Map – Projects, Capacity & Licences | Hydro Nepal",
    f"Interactive map of {len(P)} hydropower projects in Nepal from DoED: operating, under construction and survey-licensed, classified by status, capacity, province, district and river.",
    "index.html", home, active="index.html", leaflet=True, scripts=DATA_ALL + '<script src="assets/map.js"></script>',
    jsonld={"@context": "https://schema.org", "@type": "Dataset", "name": "Nepal hydropower projects", "url": SITE + "/",
            "description": "Hydropower projects of Nepal with status, capacity, river, promoter and location, compiled from the Department of Electricity Development.",
            "creator": {"@type": "Person", "name": OWNER, "url": MAIN}, "isBasedOn": "https://doed.gov.np/",
            "spatialCoverage": "Nepal", "dateModified": UPDATED, "license": "https://doed.gov.np/"}))

# ---------------- projects table ----------------
tbl = f"""<p class="eyebrow">Database</p><h1>All hydropower projects</h1>
<p class="lead">Search and sort the full list of {len(P)} DoED-listed projects. Click a column to sort, a project name for full details.</p>
<details class="card fdet" id="fdet" open><summary>Search &amp; filters</summary>{filters_html(True, True)}</details>
<div class="toolbar"><div id="count" aria-live="polite">Loading…</div><button class="btn" id="csv" type="button">Download CSV</button></div>
<div class="tablewrap"><table><thead id="thead"></thead><tbody id="tbody"></tbody></table></div>
<p style="text-align:center"><button class="btn ghost" id="more" type="button">Show more</button></p>
"""
write("projects.html", layout("All Hydropower Projects in Nepal – Searchable List | Hydro Nepal",
      f"Searchable, sortable list of {len(P)} hydropower projects in Nepal with capacity (MW), status, river, district, promoter and licence dates. Download as CSV.",
      "projects.html", tbl, active="projects.html", scripts=DATA_P + '<script src="assets/table.js"></script>'))

# ---------------- classification ----------------
cls = f"""<p class="eyebrow">Analysis</p><h1>Classification of hydropower projects</h1>
<p class="lead">See how Nepal's {len(P)} projects break down by licensing status, capacity class, province, district, river, promoter and licence year. Bars are split by status; click any row to see its projects.</p>
<div class="tabs" id="tabs" role="tablist" aria-label="Classify by"></div>
<div class="toolbar"><div class="note" id="dimnote"></div>
<label>Bar length: <select id="metric"><option value="mw">Capacity (MW)</option><option value="n">Number of projects</option></select></label></div>
<div class="keyline" id="keyline"></div>
<div class="bars card" id="bars"></div>
<h2>Province by status (MW)</h2>
<div class="tablewrap"><table id="xtab"></table></div>
<h2>How the classes are defined</h2>
<div class="prose"><ul>
<li><strong>Status</strong>: operating, under construction (construction licence), survey licensed, studied by the Government, or licence cancelled, as published by DoED.</li>
<li><strong>Capacity class</strong>: micro/mini under 1 MW; small 1–10 MW; medium 10–50 MW; large 50–100 MW; major 100–500 MW; mega 500 MW and above. These bands are this site's own convenience grouping; official definitions vary by context.</li>
<li><strong>Province and district</strong>: from the district named in DoED's location text, falling back to the coordinates matched against Survey Department boundaries. Projects spanning several districts are counted under the first listed.</li>
</ul></div>
"""
write("classification.html", layout("Hydropower Classification – by Status, Capacity, Province & River | Hydro Nepal",
      "Classify Nepal's hydropower projects by status, capacity class, province, district, river, promoter and licence year, with capacity totals.",
      "classification.html", cls, active="classification.html", scripts=DATA_P + '<script src="assets/classify.js"></script>'))

# ---------------- about ----------------
about = f"""<p class="eyebrow">About</p><h1>About Hydro Nepal</h1>
<p class="lead">An independent, open atlas of Nepal's hydropower projects by <a href="{MAIN}/" rel="noopener">{OWNER}</a>.</p>
<div class="prose">
<h2>Why hydropower matters for Nepal</h2>
<p>Nepal has thousands of rivers and streams falling from the Himalaya to the Terai plains within 150–200 km. Most are fed by both glaciers and the monsoon, giving a large and fairly reliable energy resource. Hydropower supplies the great majority of Nepal's grid electricity and, increasingly, exports to India and Bangladesh.</p>
<h2>Types of projects</h2>
<ul>
<li><strong>Run-of-river (RoR)</strong>: diverts river flow through a tunnel or canal to a powerhouse with little or no storage. Most Nepali projects are of this type.</li>
<li><strong>Peaking run-of-river (PRoR)</strong>: a RoR scheme with a daily pondage to generate more at peak demand hours.</li>
<li><strong>Storage / reservoir</strong>: a dam stores water across seasons, which firms up dry-season power and helps with irrigation and flood control.</li>
</ul>
<h2>Licensing stages</h2>
<p>Under Nepal's electricity legislation, a developer first obtains a <em>survey licence</em> to study a site, then a <em>generation (construction) licence</em> to build and operate it. DoED, under the Ministry of Energy, Water Resources and Irrigation, publishes these lists. This atlas groups them as Operating, Under construction, Survey licensed, Government studied and License cancelled.</p>
<h2 id="method">Data and methodology</h2>
<ul>
<li><strong>Project data</strong>: scraped from the public DoED pages on {UPDATED} ({len(P)} projects): <a href="{META['pages']['operating']}" rel="noopener nofollow">operating</a>, <a href="{META['pages']['operating_below_1mw']}" rel="noopener nofollow">operating below 1 MW</a>, <a href="{META['pages']['construction']}" rel="noopener nofollow">construction</a>, <a href="{META['pages']['survey']}" rel="noopener nofollow">survey</a>, <a href="{META['pages']['studied']}" rel="noopener nofollow">studied</a> and <a href="{META['pages']['cancelled']}" rel="noopener nofollow">cancelled</a>.</li>
<li><strong>Boundaries</strong>: provinces and districts from the Survey Department, Government of Nepal, simplified for the web.</li>
<li><strong>Location</strong>: DoED publishes a latitude/longitude bounding box for each licence area. The map pin is its centre and the rectangle can be shown as the &ldquo;licence area&rdquo;. It is not the exact dam or powerhouse location. {sum(1 for p in P if p['lat'] is None)} projects have no coordinates and appear in lists only.</li>
<li><strong>Dates</strong> are in the Bikram Sambat (BS) calendar as published. AD years shown on project pages are approximate conversions.</li>
<li><strong>Limits</strong>: the lists can contain spelling variants and mismatches, and statuses change often. Always verify against DoED before relying on a record.</li>
</ul>
<h2>Disclaimer</h2>
<p>This is an independent, informational project. It is not affiliated with or endorsed by DoED, the Survey Department or the Government of Nepal.</p>
</div>
{BACKLINK}"""
write("about.html", layout("About Hydro Nepal – Data Sources, Methodology & Hydropower Basics",
      "How the Hydro Nepal atlas is built: DoED licence data, Survey Department boundaries, classification methodology, and an introduction to hydropower in Nepal.",
      "about.html", about, active="about.html"))

# ---------------- project pages ----------------
ids = [p for p in P if p["lat"] is not None]


def nearby(p, n=6):
    if p["lat"] is None: return []
    c = sorted(((hav((p["lat"], p["lon"]), (q["lat"], q["lon"])), q) for q in ids if q["id"] != p["id"]), key=lambda t: t[0])
    return c[:n]


def description(p):
    loc = ", ".join(x for x in [", ".join(p["districts"]) + (" District" if len(p["districts"]) == 1 else " Districts") if p["districts"] else None, p["province"] + " Province" if p["province"] else None] if x)
    s = f"{p['name']} is a {fmt(p['mw'])} MW {p['class'].split(' (')[0].lower()} hydropower project"
    if p["river"]: s += f" on the {p['river']}" + ("" if re.search(r"khola|river|nadi|gad|kosi|gandaki|\)", p["river"], re.I) else " river")
    if loc: s += f" in {loc}, Nepal"
    s += f". It {SDESC[p['status']]}."
    out = [s]
    if p["issue_bs"]:
        ad = bs_to_ad(p["issue_bs"]); t = f"Licence {('no. ' + p['lic'] + ' ') if p['lic'] and p['lic'] != p['issue_bs'] else ''}was issued on {p['issue_bs']} BS" + (f" (about {ad} AD)" if ad else "")
        if p["promoter"]: t += f" to {p['promoter']}"
        if p["valid_bs"]: t += f", valid until {p['valid_bs']} BS"
        out.append(t + ".")
    elif p["promoter"]:
        out.append(f"The promoter is {p['promoter']}.")
    if p["cod_bs"]: out.append(f"Commercial operation began on {p['cod_bs']} BS" + (f" (about {bs_to_ad(p['cod_bs'])} AD)" if bs_to_ad(p['cod_bs']) else "") + ".")
    if p["note"]: out.append(f"DoED note: {p['note']}")
    return " ".join(out)


def facts(p):
    rows = [("Status", badge(p["status"])), ("Capacity", f"<strong>{fmt(p['mw'])} MW</strong> · {e(p['class'])}"),
            ("River", e(p["river"] or "–")),
            ("District", ", ".join(f'<a href="../projects.html?district={e(d)}">{e(d)}</a>' for d in p["districts"]) or "–"),
            ("Province", f'<a href="../province/{slug(p["province"])}.html">{e(p["province"])}</a>' if p["province"] else "–"),
            ("Local area", e(p["place"] or "–")), ("Promoter", e(p["promoter"] or "–")),
            ("Licence no.", e(p["lic"] or "–")), ("Issue date (BS)", e(p["issue_bs"] or "–")), ("Validity (BS)", e(p["valid_bs"] or "–"))]
    if p["cod_bs"]: rows.append(("Commercial operation (BS)", e(p["cod_bs"])))
    if p["lat"] is not None: rows.append(("Coordinates", f"{p['lat']:.4f}°N, {p['lon']:.4f}°E (licence-area centre)"))
    rows.append(("Source", f'<a href="{e(p["src"])}" rel="noopener nofollow">DoED list</a>'))
    return "<dl class='facts'>" + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows) + "</dl>"


for p in P:
    desc = description(p)
    near = nearby(p)
    rel = "".join(f'<li><a href="../{purl(q)}"><strong>{e(q["name"])}</strong></a><br>{fmt(q["mw"])} MW · {e(q["status"])}<br><span class="note">{d:.1f} km away</span></li>' for d, q in near)
    meta = {k: p[k] for k in ("name", "status", "lat", "lon", "bbox", "districts")}
    mapbox = '<div id="pmap" role="img" aria-label="Map of project location"></div>' if p["lat"] is not None else '<div class="card note">DoED lists no coordinates for this project, so it cannot be mapped.</div>'
    body = f"""<div class="crumbs"><a href="../index.html">Map</a> &rsaquo; <a href="../projects.html">Projects</a>{(' &rsaquo; <a href="../province/' + slug(p['province']) + '.html">' + e(p['province']) + '</a>') if p['province'] else ''}</div>
<h1>{e(p['name'])}</h1>
<p>{badge(p['status'])} &nbsp; <strong>{fmt(p['mw'])} MW</strong>{(' · ' + e(p['river'])) if p['river'] else ''}</p>
<p class="prose">{e(desc)}</p>
<div class="grid2"><div>{mapbox}</div><div class="card">{facts(p)}</div></div>
{('<h2>Nearby projects</h2><ul class="related">' + rel + '</ul>') if rel else ''}
<p><a class="btn" href="../index.html">Back to the map</a> <a class="btn ghost" href="../projects.html">All projects</a></p>
"""
    ld = {"@context": "https://schema.org", "@type": "Place", "name": p["name"], "description": desc,
          "url": f"{SITE}/{purl(p)}", "isPartOf": {"@type": "WebSite", "name": NAME, "url": SITE + "/", "publisher": {"@type": "Person", "name": OWNER, "url": MAIN}}}
    if p["lat"] is not None: ld["geo"] = {"@type": "GeoCoordinates", "latitude": p["lat"], "longitude": p["lon"]}
    pages_title = f"{p['name']} – {fmt(p['mw'])} MW Hydropower Project, {p['districts'][0] if p['districts'] else 'Nepal'} | Hydro Nepal"
    write(purl(p), layout(pages_title, desc[:300], purl(p), body, base="../", leaflet=True,
          head="", scripts=f'<script>window.HN_PROJECT={json.dumps(meta, ensure_ascii=False)}</script><script src="../assets/project.js"></script>', jsonld=ld))

# ---------------- province pages ----------------
for pr in PROVINCES:
    rows = sorted([p for p in P if p["province"] == pr], key=lambda p: -p["mw"])
    st = "".join(f'<tr><td><span class="dot" style="--c:{SCOL[s]}"></span>{s}</td><td class="num">{sum(1 for p in rows if p["status"] == s)}</td><td class="num">{fmt(tot([p for p in rows if p["status"] == s]))}</td></tr>' for s in STATUS)
    trs = "".join(f'<tr><td><a href="../{purl(p)}">{e(p["name"])}</a></td><td class="num">{fmt(p["mw"])}</td><td>{e(p["status"])}</td><td>{e(", ".join(p["districts"]))}</td><td>{e(p["river"] or "–")}</td></tr>' for p in rows)
    body = f"""<div class="crumbs"><a href="../index.html">Map</a> &rsaquo; Provinces</div>
<h1>Hydropower projects in {pr} Province</h1>
<p class="lead">{len(rows)} projects totalling {fmt(tot(rows))} MW are listed by DoED in {pr} Province, including {sum(1 for p in rows if p['status']=='Operating')} operating plants ({fmt(tot([p for p in rows if p['status']=='Operating']))} MW).</p>
<div class="tablewrap" style="max-width:520px"><table><thead><tr><th style="cursor:default">Status</th><th class="num" style="cursor:default">Projects</th><th class="num" style="cursor:default">MW</th></tr></thead><tbody>{st}</tbody></table></div>
<p><a class="btn" href="../projects.html?province={pr}">Filter &amp; map these projects</a></p>
<h2>All projects</h2>
<div class="tablewrap"><table><thead><tr><th style="cursor:default">Project</th><th class="num" style="cursor:default">MW</th><th style="cursor:default">Status</th><th style="cursor:default">District</th><th style="cursor:default">River</th></tr></thead><tbody>{trs}</tbody></table></div>
<p class="note">Other provinces: {' · '.join(f'<a href="{slug(x)}.html">{x}</a>' for x in PROVINCES if x != pr)}</p>
"""
    write(f"province/{slug(pr)}.html", layout(f"Hydropower in {pr} Province, Nepal – {len(rows)} Projects | Hydro Nepal",
          f"{len(rows)} hydropower projects in {pr} Province, Nepal ({fmt(tot(rows))} MW): operating, under construction and survey-licensed, with rivers and districts.",
          f"province/{slug(pr)}.html", body, base="../"))

# ---------------- 404, robots, sitemap, htaccess, favicon ----------------
write("404.html", layout("Page not found | Hydro Nepal", "Page not found", "404.html",
      '<h1>Page not found</h1><p>Try the <a href="/index.html">map</a> or the <a href="/projects.html">project list</a>.</p>', base="/"))
urls = ["", "projects.html", "classification.html", "about.html"] + [f"province/{slug(x)}.html" for x in PROVINCES] + [purl(p) for p in P]
today = datetime.date.today().isoformat()
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + "".join(f"<url><loc>{SITE}/{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
write(".htaccess", """ErrorDocument 404 /404.html
<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml
</IfModule>
<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType application/json "access plus 1 day"
ExpiresByType text/css "access plus 1 week"
ExpiresByType application/javascript "access plus 1 week"
</IfModule>
""")
write("assets/favicon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#0b6e8a"/><path d="M18 4 8 18h7l-2 10 11-15h-7z" fill="#fff"/></svg>')
print("pages written:", len(urls) + 2)
