"""Rebuild the processed snapshot and audit tables offline from checksummed inputs."""
import csv
import hashlib
import json
import math
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

from pypdf import PdfReader
from sources import BASE, CACHE, YEARS, gvd, unodc, who

ROOT = BASE.parent
OUT = BASE / "processed"
AN = "firearm_homicides_country_year.csv"
PR = "country_gun_profile.csv"
RATE = "firearm_homicide_rate"
COUNT = "firearm_homicides"
AVG = "avg_2013_2022_firearm_homicide_rate"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows, fields):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)


def uganda(panel):
    for year, page in [(2020,82),(2021,40),(2022,43)]:
        s = " ".join(PdfReader(CACHE / f"uganda{year}.pdf").pages[page-1].extract_text().split())
        m = re.search(r"A total of (\d+) (?:people|persons) were shot dead", s, re.I)
        assert m and "shooting" in s.lower()
        n = int(m[1])
        pop = int(panel["UGA", year]["population"])
        yield dict(iso="UGA",year=year,source=f"UPF{year}",record=f"PDF page {page}: victims, murder by shooting",
                   count=n,pop=pop,rate=n*100000/pop,total=None,reason="",
                   note="Reported victims all ages/sexes. KAGGLE_firearm_homicides_country_year: UGA/"+str(year)+"/population")


def rate_text(value):
    # The source stores rates to three decimals. Preserve positive values below this precision.
    return str(round(value,3)) if round(value,3) or not value else format(value,".9g")


def coverage(profiles):
    values = list(profiles.values())
    paired = [r for r in values if r[AVG] and r["firearms_per_100_people"]]
    return {field:{name:{"profiles":sum(r[field]==name for r in values),
                         "paired":sum(r[field]==name for r in paired)} for name in sorted({r[field] for r in values})}
            for field in ["income_group","region"]}


def main():
    for r in read(BASE/"SOURCE_REGISTRY.csv"):
        if r["sha256"]:
            folder = BASE if r["cache_file"].startswith("../") else CACHE
            assert hashlib.sha256((folder/r["cache_file"]).read_bytes()).hexdigest()==r["sha256"], r["source_id"]
    raw_profiles, raw_annual = read(ROOT/PR), read(ROOT/AN)
    profiles = {r["iso3"]:r.copy() for r in raw_profiles}
    panel = {(r["iso3"],int(r["year"])):r.copy() for r in raw_annual}
    assert len(profiles)==len(raw_profiles)==217 and len(panel)==len(raw_annual)==3120
    before = coverage(profiles)
    gaps = {(iso,y) for iso in profiles for y in YEARS if not panel.get((iso,y),{}).get(RATE)}
    assert len(gaps)==1503
    mirror = [r for r in read(CACHE/"owid.csv") if (r["Code"],int(r["Year"])) in gaps]
    assert not mirror, "New OWID vintage requires lineage review."
    candidates = defaultdict(list)
    for records in [unodc(), gvd(), who(profiles), uganda(panel)]:
        for r in records:
            if r["iso"] in profiles:
                candidates[r["iso"],r["year"]].append(r)
    audit, staging, years_summary, unresolved = [], [], [], []
    adds = Counter()
    changed = set()
    def log(iso,y,metric,old,new,source,record,unit,method):
        audit.append(dict(iso3=iso,country=profiles[iso]["country"],year=y,metric=metric,original=old,enriched=new,
                          source_id=source,record_id=record,unit=unit,transformation=method,status="verified"))

    for key, rows in sorted(candidates.items()):
        iso,y = key
        original = panel.get(key,{})
        eligible = []
        for r in rows:
            reason = r["reason"]
            n = r["count"]
            if not reason and (not float(n).is_integer() or n<0 or r["rate"] is None or not math.isfinite(r["rate"]) or r["rate"]<0):
                reason = "invalid_count_or_rate"
            if not reason and original.get(COUNT) and n!=float(original[COUNT]):
                reason = "conflicts_with_original_count"
            if not reason and original.get(RATE) and abs(float(original[RATE])-r["rate"])>0.000501:
                reason = "different_original_rate_or_denominator"
            if not reason and original.get("homicides") and n>float(original["homicides"]):
                reason = "exceeds_reported_total_check_universe"
            if reason:
                staging.append(dict(**{k:v for k,v in r.items() if k!="reason"},reason=reason,
                                    original_count=original.get(COUNT,""),original_rate=original.get(RATE,"")))
            else:
                eligible.append(r)
        if key not in gaps or not eligible:
            continue
        if len({r["count"] for r in eligible})!=1:
            for r in eligible:
                staging.append(dict(r,reason="conflicting_observed_counts",original_count=original.get(COUNT,""),original_rate=original.get(RATE,"")))
            continue
        # Same count across releases: retain official UNODC rate before archived GVD.
        # Uganda registry has a separate case series; read national victim totals directly.
        r = eligible[0]
        if key not in panel:
            new = dict.fromkeys(raw_annual[0],"")
            new.update({f:profiles[iso][f] for f in ["iso3","country","income_group","region"]})
            new["year"] = str(y)
            panel[key] = new
        row = panel[key]
        def fill(field,value,unit,method):
            assert row[field]==""
            row[field] = value
            log(iso,y,field,"",value,r["source"],r["record"],unit,method)
        method = "Published crude rate; UNODC WPP denominator" if r["source"]=="UNODC" else f"100000 * {r['count']} / {r['pop']}; {r['note']}"
        fill(RATE,rate_text(r["rate"]),"victims per 100000",method)
        # Existing DAX divides counts by the panel population and homicide total. Do not
        # expose a numerator to that share if the total belongs to an unverified universe.
        matched_total = not row["homicides"] or r["total"] is not None and float(row["homicides"])==r["total"]
        if matched_total and not row[COUNT]:
            fill(COUNT,str(int(r["count"])),"victims","Observed national victim count; "+r["note"])
            if not row["population"] and not original and r["pop"] and float(r["pop"]).is_integer():
                fill("population",str(int(r["pop"])),"persons","Same source population for an added annual row")
            if row["homicides"] and float(row["homicides"])>0 and not row["firearm_share_of_homicides_pct"]:
                fill("firearm_share_of_homicides_pct",str(round(100*r["count"]/float(row["homicides"]),3)),"percent","100 * count / matched reported total")
        elif not row[COUNT]:
            staging.append(dict(r,reason="rate_integrated_count_held_unmatched_total_for_DAX_share",
                                original_count="",original_rate=""))
        changed.add(iso)
        adds[r["source"]] += 1

    for iso,p in profiles.items():
        annual = [r for (c,y),r in panel.items() if c==iso]
        period = [r for r in annual if int(r["year"]) in YEARS]
        rates = [float(r[RATE]) for r in period if r[RATE]]
        baseline_n = sum((iso,y) not in gaps for y in YEARS)
        years_summary.append(dict(iso3=iso,country=p["country"],before=baseline_n,after=len(rates),
                                  valid_years=" ".join(sorted(r["year"] for r in period if r[RATE]))))
        if iso not in changed: continue
        recalcs = {AVG:rate_text(mean(rates))}
        latest = max((r for r in annual if r[RATE]),key=lambda r:int(r["year"]))
        if int(latest["year"])>int(p["latest_firearm_homicide_rate_year"] or 0):
            recalcs.update(latest_firearm_homicide_rate=latest[RATE],latest_firearm_homicide_rate_year=latest["year"])
        shares = [float(r["firearm_share_of_homicides_pct"]) for r in period if r["firearm_share_of_homicides_pct"]]
        if any(x["iso3"]==iso and x["metric"]=="firearm_share_of_homicides_pct" for x in audit):
            recalcs["avg_2013_2022_firearm_share_of_homicides_pct"]=str(round(mean(shares),3))
        for k,v in recalcs.items():
            if p[k]!=v:
                log(iso,"2013-2022" if k.startswith("avg") else latest["year"],k,p[k],v,"DERIVED",iso+"/processed annual rows",
                    "year" if k.endswith("year") else "percent" if "pct" in k else "victims per 100000",
                    "Unweighted mean of available annual values" if k.startswith("avg") else "Latest reported year")
                p[k]=v
    reasons=defaultdict(set)
    for r in staging:reasons[r["iso"],r["year"]].add(r["reason"])
    for iso,y in sorted(gaps):
        if not panel.get((iso,y),{}).get(RATE):
            unresolved.append(dict(iso3=iso,country=profiles[iso]["country"],income_group=profiles[iso]["income_group"],year=y,
                                   reasons="|".join(sorted(reasons[iso,y])) or "no_verified_national_record"))
    for r in raw_annual:
        row=panel[r["iso3"],int(r["year"])]
        assert all(not v or row[k]==v for k,v in r.items()), (r["iso3"],r["year"])
    assert sum(adds.values())+len(unresolved)==len(gaps)
    OUT.mkdir(exist_ok=True)
    write(OUT/AN,[panel[k] for k in sorted(panel)],raw_annual[0])
    write(OUT/PR,profiles.values(),raw_profiles[0])
    for f in ("civilian_firearms_2017.csv","homicide_long_run_western_europe.csv"):
        shutil.copyfile(ROOT/f, OUT/f)
    for name,records in [("ENRICHMENT_LOG",audit),("STAGING_AND_CONFLICTS",staging),
                         ("UNRESOLVED",unresolved),("COUNTRY_YEARS",years_summary)]:
        write(BASE/(name+".csv"),records,records[0])
    peers=[float(r[AVG]) for r in profiles.values() if r[AVG] and r["iso3"]!="USA" and r["income_group"]=="High income" and r["region"]!="Latin America & Caribbean"]
    qa=dict(before=before,after=coverage(profiles),annual_rows=len(panel),missing_counts=sum(not r[COUNT] for r in panel.values()),
            peer_n=len(peers),peer_median=median(peers),added_rates_by_source=adds,unresolved=len(unresolved),
            added_counts=sum(r["metric"]==COUNT for r in audit),original_rate_years=2170-len(gaps),
            final_rate_years=2170-len(unresolved),staging_reasons=Counter(r["reason"] for r in staging),
            annual_coverage_by_year={y:{"before":sum((iso,y) not in gaps for iso in profiles),
                                       "after":sum(bool(panel.get((iso,y),{}).get(RATE)) for iso in profiles)} for y in YEARS})
    (BASE/"QUALITY.json").write_text(json.dumps(qa,indent=2),encoding="utf8")
    print(json.dumps({k:qa[k] for k in ["added_rates_by_source","added_counts","annual_rows","missing_counts","peer_n","peer_median","unresolved"]}))


if __name__=="__main__":
    main()
