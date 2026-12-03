"""Extract national, all-age, both-sex victim observations from the pinned cache."""
import csv
import io
import re
import zipfile
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

import pandas as pd

BASE = Path(__file__).resolve().parent
CACHE = BASE / "cache"
YEARS = range(2013, 2023)


def unodc():
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    records = defaultdict(dict)
    with zipfile.ZipFile(CACHE / "unodc.xlsx") as book:
        strings = ["".join(s.itertext()) for s in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        for _, row in ET.iterparse(book.open("xl/worksheets/sheet1.xml"), events=("end",)):
            if row.tag != ns + "row":
                continue
            cells = {}
            for cell in row.findall(ns + "c"):
                v = cell.findtext(ns + "v")
                cells[re.match(r"[A-Z]+", cell.get("r"))[0]] = strings[int(v)] if cell.get("t") == "s" else v
            if (cells.get("E") == "Victims of intentional homicide" and cells.get("H") == cells.get("I") == "Total"
                    and cells.get("J", "") in {str(y) for y in YEARS}):
                key = cells["A"], int(cells["J"])
                if cells["F"] == "by mechanisms" and cells["G"] == "Firearms or explosives - firearms":
                    field = {"Counts": "count", "Rate per 100,000 population": "rate"}.get(cells["K"])
                    if field:
                        assert field not in records[key], key
                        records[key][field] = float(cells["L"])
                        records[key][field + "_id"] = row.get("r")
                        records[key]["agency"] = cells["M"]
                elif cells["F"] == cells["G"] == "Total" and cells["K"] == "Counts":
                    records[key]["total"] = float(cells["L"])
            row.clear()
    for (iso, year), r in records.items():
        if "count" in r and "rate" in r:
            yield dict(iso=iso, year=year, source="UNODC", record=f"sheet1 rows {r['count_id']}/{r['rate_id']}",
                       count=r["count"], rate=r["rate"], pop=None, total=r.get("total"), note=r["agency"],
                       reason="" if not re.search("estimat|adjust|model", r["agency"], re.I) else "estimate")


def gvd():
    with (CACHE / "gvd.csv").open(encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["population"] == "Total" and r["indicator"] == "Homicide intentional"
                and int(r["year"]) in YEARS]
    totals = {(r["country_code"], r["year"]): r for r in rows if r["mechanism"] == "All"}
    for r in rows:
        if r["mechanism"] != "Firearm":
            continue
        agency = r["source_name"]
        reason = ""
        if not r["entry_comment"].startswith("Data collected and/or validated") or "Health Metrics" in agency:
            reason = "modeled_or_imputed"
        elif not (agency.startswith("National ") and agency != "National Media" or agency == "UN Office On Drugs and Crime"):
            reason = "underlying_victim_series_unverified"
        if r["country_code"] == "UGA" and not reason:
            reason = "national_police_case_vs_victim_unit_requires_primary_report"
        pop, count = int(r["count_population"]), int(r["count"])
        assert pop > 0 and count >= 0
        total = totals.get((r["country_code"], r["year"]), {})
        yield dict(iso=r["country_code"], year=int(r["year"]), source="GVD",
                   record=f"{r['country_code']}/{r['year']}/Homicide intentional/Firearm/Total",
                   count=count, rate=count*100000/pop, pop=pop,
                   total=int(total["count"]) if total.get("source_name") == agency and total.get("entry_comment")==r["entry_comment"] else None,
                   reason=reason, note=f"{agency} | {r['entry_comment']} | {r['source_url']}")


def zipped(name):
    with zipfile.ZipFile(CACHE / (name + ".zip")) as z:
        return list(csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode("latin1"))))


def who(profiles):
    by_name = {r["country"]: iso for iso, r in profiles.items()}
    aliases = {"Egypt":"EGY","United States of America":"USA","Republic of Korea":"KOR","Turkey":"TUR",
               "Venezuela":"VEN","Kyrgyzstan":"KGZ","Iran (Islamic Republic of)":"IRN","Bahamas":"BHS",
               "Russian Federation":"RUS","Slovakia":"SVK","Macau":"MAC","Hong Kong SAR":"HKG",
               "Viet Nam":"VNM","Saint Lucia":"LCA","Saint Kitts and Nevis":"KNA","Trinidad and Tobago":"TTO"}
    codes = {r["country"]: by_name.get(r["name"], aliases.get(r["name"])) for r in zipped("mort_country_codes")}
    notes = defaultdict(list)
    for r in zipped("mort_notes"):
        notes[r["country"]].append((int(r["year"]), r["note"]))
    pops = defaultdict(dict)
    for r in zipped("mort_pop"):
        if not r["Admin1"] and not r["SubDiv"] and int(r["Year"]) in YEARS and r["Pop1"]:
            k = r["Country"], int(r["Year"])
            assert r["Sex"] not in pops[k]
            pops[k][r["Sex"]] = float(r["Pop1"])
    for part in (4,5,6):
        cols = ["Country","Admin1","SubDiv","Year","List","Cause","Sex","Deaths1"]
        data = pd.read_csv(CACHE / f"morticd10_part{part}.zip", usecols=cols, dtype=str, keep_default_na=False)
        data = data[data.Year.isin(map(str, YEARS)) & data.Admin1.eq("") & data.SubDiv.eq("") & data.List.isin(["103","104"])]
        # AAA is all causes. Only explicitly reported assault-by-firearm cells may contribute.
        data = data[data.Cause.str.match(r"^(AAA|X9[345]|U014)")]
        for (code, yr), group in data.groupby(["Country","Year"]):
            iso, year = codes.get(code), int(yr)
            if iso not in profiles:
                continue
            cells = group[group.Cause.str.match(r"^(X9[345]|U014)")].copy()
            if cells.empty:
                continue
            reasons = []
            registered_sexes = set(group.loc[group.Cause.str.startswith("AAA"), "Sex"])
            pop = pops[code, year]
            if set(pop) != {"1","2"} or not all(pop.values()):
                reasons.append("unmatched_WHO_denominator")
            if group.List.nunique()!=1 or cells.duplicated(["Cause","Sex"]).any() or cells.Deaths1.eq("").any():
                reasons.append("ambiguous_coding")
            pairs = set(zip(cells.Sex, cells.Cause.str[:3]))
            if not {"1","2"} <= registered_sexes or any((sex,c) not in pairs for sex in registered_sexes for c in ("X93","X94","X95")):
                reasons.append("incomplete_explicit_sex_mechanism_cells")
            if any(y==year or (y<=year and "as from" in txt.lower() and "exclude" in txt.lower()) for y,txt in notes[code]):
                reasons.append("geographic_note")
            if any(len(code3)>3 and code3[:3] in set(cells.Cause) for code3 in cells.Cause):
                reasons.append("mixed_parent_child_codes")
            if iso == "ZAF":
                reasons.append("known_firearm_intent_coding_issue")
            n = sum(int(x) for x in cells.Deaths1 if x)
            denom = sum(pop.values())
            yield dict(iso=iso,year=year,source="WHO",record=f"part{part}/{code}/{year}/national/list {','.join(group.List.unique())}/X93-X95+U014/Deaths1",
                       count=n,rate=n*100000/denom if denom else None,pop=denom or None,total=None,
                       reason="|".join(reasons), note="CRVS registered assault deaths; national scope; WHO Pop1 same area/year; registration completeness varies")
