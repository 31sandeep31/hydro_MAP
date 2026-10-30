"""Build web-ready data for the Hydro Nepal site.

Inputs  (../data): doed_projects_raw.json (DoED), province.json + districts/*.json (Survey Department boundaries)
Outputs (../site/data): projects.json, provinces.json, districts.json, meta.json
Run:  python tools/build_data.py
"""
import json, re, difflib, glob, os, collections
from shapely.geometry import shape, Point

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA, OUT = os.path.join(ROOT, "data"), os.path.join(ROOT, "site", "data")
os.makedirs(OUT, exist_ok=True)
load = lambda p: json.load(open(p, encoding="utf-8"))

def round_coords(c, n=4):
    return [round_coords(x, n) for x in c] if isinstance(c[0], list) else [round(c[0], n), round(c[1], n)]

def simplify_feature(f, tol, props):
    g = shape(f["geometry"]).simplify(tol, preserve_topology=True)
    geo = json.loads(json.dumps(g.__geo_interface__))
    geo["coordinates"] = round_coords(geo["coordinates"])
    return {"type": "Feature", "properties": props, "geometry": geo}, shape(f["geometry"])

# ---------- boundaries (Survey Department) ----------
prov_feats, prov_geoms = [], {}
for f in load(os.path.join(DATA, "province.json"))["features"]:
    nm = f["properties"]["name"]
    sf, g = simplify_feature(f, 0.004, {"name": nm, "label": f["properties"]["Province"]})
    prov_feats.append(sf); prov_geoms[nm] = g

dist_feats, dist_geoms, dist_prov = [], {}, {}
for p in glob.glob(os.path.join(DATA, "districts", "*.json")):
    for f in load(p)["features"]:
        pr = f["properties"]
        nm = pr["District"]
        sf, g = simplify_feature(f, 0.002, {"name": nm, "province": os.path.basename(p)[:-5]})
        dist_feats.append(sf); dist_geoms[nm] = g; dist_prov[nm] = os.path.basename(p)[:-5]
DNAMES = list(dist_geoms)
ALIASES = {"chitwan": "Chitawan", "udayapur": "Udayapur", "sindhupalchowk": "Sindhupalchok",
           "sindhupalchok": "Sindhupalchok", "kavre": "Kavrepalanchok", "kabhre": "Kavrepalanchok",
           "tanahun": "Tanahu", "tanahu": "Tanahu", 
           "rukum": "Rukum West", "nawalparasi": "Nawalpur", "dhanusa": "Dhanusha", "terhathum": "Terhathum"}

def norm_district(s):
    k = re.sub(r"[^a-z]", "", s.lower())
    if k in ALIASES: return ALIASES[k]
    m = difflib.get_close_matches(s.strip().title(), DNAMES, n=1, cutoff=0.75)
    return m[0] if m else None

# ---------- classification helpers ----------
def cap_class(mw):
    if mw < 1: return "Micro/Mini (<1 MW)"
    if mw < 10: return "Small (1–10 MW)"
    if mw < 50: return "Medium (10–50 MW)"
    if mw < 100: return "Large (50–100 MW)"
    if mw < 500: return "Major (100–500 MW)"
    return "Mega (500+ MW)"

# ---------- projects (DoED) ----------
raw = load(os.path.join(DATA, "doed_projects_raw.json"))
projects, unmatched, mismatch = [], collections.Counter(), 0
for i, p in enumerate(raw["projects"], 1):
    lat, lon = p["lat"], p["lon"]
    parsed = []
    for grp in re.findall(r"\(([^)]*)\)", p["district_raw"] or ""):
        d = norm_district(grp)
        if d and d not in parsed: parsed.append(d)
        elif not d: unmatched[grp] += 1
    pip = None
    if lat is not None:
        pt = Point(lon, lat)
        pip = next((n for n, g in dist_geoms.items() if g.contains(pt)), None)
        if pip is None:  # coordinate on boundary / slightly outside
            pip = min(dist_geoms, key=lambda n: dist_geoms[n].distance(pt))
            if dist_geoms[pip].distance(pt) > 0.05: pip = None
    # DoED writes "Rukum"/"Nawalparasi" for the post-2015 split districts; use the coordinate to pick the half
    parsed = [pip if pip and (d in ("Rukum West", "Nawalpur")) and pip in ("Rukum East", "Rukum West", "Nawalpur", "Parasi") and pip[:4] == d[:4] else d for d in parsed]
    districts = parsed or ([pip] if pip else [])
    if parsed and pip and pip not in parsed: mismatch += 1
    primary = districts[0] if districts else None
    date_bs = p["issue_date_bs"] or ""
    yr = int(date_bs[:4]) if re.match(r"\d{4}", date_bs) else None
    river = (p["river"] or "").strip()
    projects.append({
        "id": i, "name": p["name"].strip(), "mw": p["capacity_mw"], "river": river or None,
        "status": p["status"], "class": cap_class(p["capacity_mw"] or 0),
        "lic": p["license_no"], "issue_bs": p["issue_date_bs"], "valid_bs": p["validity_bs"],
        "cod_bs": p["cod_bs"], "issue_year_bs": yr,
        "promoter": p["promoter"], "address": p["address"], "note": p["note"],
        "lat": lat, "lon": lon,
        "bbox": [p["lat_s"], p["lon_w"], p["lat_n"], p["lon_e"]] if p["lat_s"] is not None else None,
        "districts": districts, "district": primary,
        "province": dist_prov.get(primary) if primary else None,
        "place": (re.sub(r"\s*\([^)]*\)", "", p["district_raw"] or "").strip(" ,") or None),
        "src": p["source_url"],
    })

json.dump(projects, open(os.path.join(OUT, "projects.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
json.dump({"type": "FeatureCollection", "features": prov_feats}, open(os.path.join(OUT, "provinces.json"), "w"), separators=(",", ":"))
json.dump({"type": "FeatureCollection", "features": dist_feats}, open(os.path.join(OUT, "districts.json"), "w"), separators=(",", ":"))
json.dump({"generated_at": raw["generated_at"], "source": raw["source"], "source_url": raw["source_url"], "pages": raw["pages"], "count": len(projects)},
          open(os.path.join(OUT, "meta.json"), "w"), indent=1)
print("projects", len(projects), "no district", sum(1 for x in projects if not x["district"]),
      "no coords", sum(1 for x in projects if x["lat"] is None), "pip/parsed mismatch", mismatch)
print("unmatched district tokens:", dict(unmatched))
for f in ("projects", "provinces", "districts"):
    print(f, os.path.getsize(os.path.join(OUT, f + ".json")) // 1024, "KB")
