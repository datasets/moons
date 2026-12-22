"""Build data/ from the JPL pages in archive/.
    python3 scripts/build.py        (standard library only)

Joins JPL's discovery, physical and orbit tables on planet and moon, adds Earth's Moon (which the
discovery table leaves out) and works out the year each moon was announced from the circular JPL cites.
Stops if a table changes shape, a planet's rows do not match JPL's own count, a moon repeats,
a row in one table has no partner, or a cited circular has no date in scripts/circulars.csv.
"""
import collections, csv, json, pathlib, re
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLANETS = ["Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto"]
LETTER = {"J": "Jupiter", "S": "Saturn", "U": "Uranus", "N": "Neptune", "P": "Pluto"}
DISC_HEAD = ["IAU number", "IAU name", "provisional designation", "year discovered",
             "discoverer(s)/spacecraft mission", "references"]
PHYS_HEAD = ["Planet", "Satellite", "Code", "GM (km3/s2)", "Mean Radius (km)", "Mean Density (g/cm3)"]
ELEM_HEAD = ["ID", "Planet", "Satellite", "Code", "Ephemeris", "Frame", "Epoch (TDB)", "a (km)", "e", "ω (deg)",
             "M (deg)", "i (deg)", "node (deg)", "P (days)", "Papsis (yr)", "Pnode (yr)", "R.A. (deg)", "Dec. (deg)",
             "Tilt (deg)", "Ref."]
# JPL's orbit table misspells two names and lists Puck twice. URA182 is the fit to Uranus's main moons and rings.
SPELLING = {"Magaclite": "Megaclite", "Philophrosyn": "Philophrosyne"}
PREFER_EPHEMERIS = {("Uranus", "Puck"): "URA182"}
NO_ORBIT = {"S/2009 S1"}  # a moonlet in Saturn's rings, not in JPL's orbit table


def stop(msg):
    raise SystemExit("build: " + msg)


class Tables(HTMLParser):
    """Every table on the page as rows of cell text. Copes with JPL's unclosed <td> tags."""

    def __init__(self):
        super().__init__()
        self.tables, self.cell = [], None

    def close_cell(self):
        if self.cell is not None:
            self.tables[-1][-1].append(" ".join("".join(self.cell).split()))
            self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.tables.append([])
        elif tag == "tr" and self.tables:
            self.close_cell()
            self.tables[-1].append([])
        elif tag in ("td", "th") and self.tables:
            self.close_cell()
            self.cell = []
        elif tag == "br" and self.cell is not None:
            self.cell.append(" ")

    def handle_endtag(self, tag):
        if tag in ("td", "th", "tr", "table"):
            self.close_cell()

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)


def tables(name):
    p = Tables()
    p.feed((ROOT / "archive" / name).read_text(encoding="utf-8"))
    return p.tables


def number(text, what, allow=("", "-", "n/a")):
    """JPL's number as printed, without a trailing point. Blank where JPL gives none."""
    if text in allow:
        return ""
    if not re.fullmatch(r"-?\d+(\.\d*)?", text):
        stop(f"{what}: not a number: {text!r}")
    return text.rstrip(".") if text.endswith(".") else text


def write(name, rows):
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


circulars = {r["circular"]: r["date"] for r in csv.DictReader(open(ROOT / "scripts" / "circulars.csv"))}


def announced(reference):
    """Year of the first circular cited. MPEC numbers carry their year; IAUC and CBET dates are looked up."""
    if reference == "IAU WGPSN":  # the naming group's list, not an announcement
        return None
    m = re.match(r"MPEC (\d{4})-[A-Z]\d+$", reference)
    if m:
        return int(m[1])
    m = re.match(r"(?:IAUC|CBET) \d+", reference)
    if not m or m[0] not in circulars:
        stop(f"no date for {reference!r}: look it up and add it to scripts/circulars.csv")
    return int(circulars[m[0]][:4])


retrieved = json.loads((ROOT / "archive" / "sources.json").read_text())["retrieved"]
this_year = int(retrieved[:4])

# Discovery table: a header row, then a section row per planet with JPL's own count
rows, stated, planet = [], {}, None
page = tables("discovery.html")[0]
if page[0] != DISC_HEAD:
    stop(f"discovery table columns changed: {page[0]}")
for r in page[1:]:
    if len(r) == 1:
        m = re.fullmatch(r"Satellites of (?:Dwarf Planet )?(\w+): (\d+)", r[0])
        if not m or m[1] not in PLANETS or m[1] in stated:
            stop(f"unexpected section row {r}")
        planet = m[1]
        stated[planet] = int(m[2])
        continue
    if len(r) != 6 or planet is None:
        stop(f"unexpected row {r}")
    num, name, desig, years, who, ref = r
    if not (name or desig) or not who or not ref:
        stop(f"row without a name, discoverer or reference: {r}")
    if num and not re.fullmatch(r"[IVXLC]+", num):
        stop(f"odd IAU number {num!r}")
    m = re.fullmatch(r"(\d{4})(?:, (\d{4}))?", years)
    if not m:
        stop(f"odd year {years!r} for {name or desig}")
    if desig:
        d = re.match(r"S/\d{4} (?:([JSUNP])|\(134340\) )", desig)
        if not d or (LETTER[d[1]] if d[1] else "Pluto") != planet:
            stop(f"designation {desig!r} does not belong to {planet}")
    first, second, told = int(m[1]), m[2] or "", announced(ref)
    if not 1610 <= first <= this_year or (told and not first <= told <= this_year):
        stop(f"{name or desig}: found {first}, announced {told}")
    rows.append({"moon": name or desig, "planet": planet, "name": name, "provisional_designation": desig,
                 "iau_number": num, "year_discovered": first, "year_confirmed": second, "year_announced": told or "",
                 "discoverers": re.sub(r",(\s*,)+", ",", who), "reference": ref})
found = collections.Counter(r["planet"] for r in rows)
if dict(found) != stated:
    stop(f"rows per planet {dict(found)} do not match JPL's counts {stated}")
text = re.sub(r"\s+", " ", (ROOT / "archive" / "discovery.html").read_text(encoding="utf-8"))
m = re.search(r"A total of (?:<[^>]+>)*(\d+)", text)
if not m or int(m[1]) != len(rows):
    stop(f"{len(rows)} rows, JPL's page says {m and m[1]}")
if set(stated) != set(PLANETS) - {"Mercury", "Venus", "Earth"}:
    stop(f"planets changed: {sorted(stated)}")
rows.insert(0, {"moon": "Moon", "planet": "Earth", "name": "Moon", "provisional_designation": "", "iau_number": "",
                "year_discovered": "", "year_confirmed": "", "year_announced": "", "discoverers": "", "reference": ""})
keys = {(r["planet"], r["moon"]) for r in rows}
if len({r["moon"] for r in rows}) != len(rows):
    stop("a moon is listed twice")

# Physical table
page = tables("phys_par.html")[0]
if page[0] != PHYS_HEAD or page[1] != ["value", "sigma", "ref"] * 3:
    stop(f"physical table columns changed: {page[:2]}")
phys = {}
for r in page[2:]:
    k = (r[0], SPELLING.get(r[1], r[1]))
    if len(r) != 12 or k in phys or k not in keys:
        stop(f"physical table row does not fit: {r}")
    gm = "" if r[3].startswith("<") else number(r[3], f"GM of {k}")  # upper limits (Styx, Kerberos) left blank
    phys[k] = {"code": r[2], "radius_km": number(r[6], k), "radius_uncertainty_km": number(r[7], k),
               "density_g_cm3": number(r[9], k), "density_uncertainty_g_cm3": number(r[10], k), "gm_km3_s2": gm}

# Orbit table
page = tables("elem.html")[0]
if page[0] != ELEM_HEAD:
    stop(f"orbit table columns changed: {page[0]}")
elem = {}
for r in page[1:]:
    if len(r) != len(ELEM_HEAD):
        stop(f"orbit table row does not fit: {r}")
    name = SPELLING.get(r[2], r[2])
    m = re.fullmatch(r"S(\d{4})_([A-Z])_?(\d+)", name)
    k = (r[1], f"S/{m[1]} {m[2]}{m[3]}" if m else name)
    if k not in keys:
        # A moon named since JPL last touched this table
        alias = [x["moon"] for x in rows if x["planet"] == r[1] and x["provisional_designation"] == k[1]]
        if len(alias) != 1:
            stop(f"orbit row {k} is not in the discovery table")
        k = (r[1], alias[0])
    if k in PREFER_EPHEMERIS and r[4] != PREFER_EPHEMERIS[k]:
        continue
    if k in elem:
        stop(f"{k} has two orbits")
    if r[5] not in ("ecliptic", "equatorial", "Laplace"):
        stop(f"odd reference plane {r[5]!r}")
    e, i = number(r[8], k), number(r[11], k)
    if not (0 <= float(e) < 1 and 0 <= float(i) <= 180 and float(r[7]) > 0 and float(r[13]) > 0):
        stop(f"orbit out of range: {r}")
    elem[k] = {"code": r[3], "distance_km": number(r[7], k), "orbital_period_days": number(r[13], k),
               "eccentricity": e, "inclination_deg": i, "inclination_plane": r[5]}
missing = {k[1] for k in keys - set(elem)}
if not missing <= NO_ORBIT:
    stop(f"no orbit for {sorted(missing - NO_ORBIT)}")

PHYS = ["radius_km", "radius_uncertainty_km", "density_g_cm3", "density_uncertainty_g_cm3", "gm_km3_s2"]
ORBIT = ["distance_km", "orbital_period_days", "eccentricity", "inclination_deg", "inclination_plane"]
for r in rows:
    k = (r["planet"], r["moon"])
    p, o = phys.get(k, {}), elem.get(k, {})
    if p and o and p["code"] != o["code"]:
        stop(f"{k}: codes differ between tables, {p['code']} and {o['code']}")
    r["jpl_code"] = o.get("code") or p.get("code") or ""
    r.update({c: p.get(c, "") for c in PHYS})
    r.update({c: o.get(c, "") for c in ORBIT})
codes = [r["jpl_code"] for r in rows if r["jpl_code"]]
if len(set(codes)) != len(codes):
    stop("a JPL code repeats")
# Kepler's third law: period and distance must agree for each planet (catches a row matched to the wrong orbit)
for p in PLANETS:
    ks = sorted(float(r["distance_km"]) ** 3 / float(r["orbital_period_days"]) ** 2 for r in rows if r["planet"] == p and r["distance_km"])
    if ks and not (0.9 * ks[len(ks) // 2] < ks[0] and ks[-1] < 1.1 * ks[len(ks) // 2]):
        stop(f"{p}: distances and periods do not agree ({ks[0]:.3g} to {ks[-1]:.3g})")
if len(rows) < 461:
    stop(f"only {len(rows)} moons")
write("moon-list.csv", rows)

# Moons per planet
out = []
for p in PLANETS:
    mine = [r for r in rows if r["planet"] == p]
    sized = [r for r in mine if r["radius_km"]]
    big = max(sized, key=lambda r: float(r["radius_km"])) if sized else {}
    out.append({"planet": p, "type": "dwarf planet" if p == "Pluto" else "planet", "moons": len(mine),
                "named_moons": sum(1 for r in mine if r["name"]), "moons_with_size": len(sized),
                "first_discovered": min((r["year_discovered"] for r in mine if r["year_discovered"]), default=""),
                "largest_moon": big.get("moon", ""), "largest_moon_radius_km": big.get("radius_km", "")})
write("moons-by-planet.csv", out)

# Number known at the end of each year. Known from the year announced, or found where no circular is cited.
out = []
with_moons = [p for p in PLANETS if found.get(p) or p == "Earth"]
for y in range(1610, this_year + 1):
    for p in ["All"] + with_moons:
        mine = [r for r in rows if p in ("All", r["planet"])]
        new = [r for r in mine if r["year_discovered"] and (r["year_announced"] or r["year_discovered"]) == y]
        known = [r for r in mine if not r["year_discovered"] or (r["year_announced"] or r["year_discovered"]) <= y]
        out.append({"year": y, "planet": p, "new_moons": len(new), "known_moons": len(known),
                    "first_seen": sum(1 for r in mine if r["year_discovered"] == y)})
if out[-len(with_moons) - 1]["known_moons"] != len(rows):
    stop("yearly count does not end at the total")
write("moons-by-year.csv", out)
