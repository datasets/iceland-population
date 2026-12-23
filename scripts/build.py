"""Build Iceland's population, births, deaths and migration since the 1703 census from Statistics Iceland's
PxWeb API (px.hagstofa.is).

Writes data/population.csv (one row a year), data/quarterly.csv (from the end of 2010), data/immigrants.csv
(foreign citizens since 1950, immigrants since 1995) and data/census.csv (22 censuses, 1703 to 2021).
Standard library only. Run: python3 scripts/build.py   (add --archive to keep the raw answers in archive/)
"""
import csv
import itertools
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://px.hagstofa.is/pxen/api/v1/en/Ibuar/"
# name: (table, selection by code; variables left out come back whole)
TABLES = {
    "key-figures": ("mannfjoldi/1_yfirlit/yfirlit_mannfjolda/MAN00000.px", {}),
    "births": ("Faeddirdanir/faeddir/faedingar/MAN05203.px", {"Kyn": ["0"]}),
    "fertility": ("Faeddirdanir/faeddir/faedingar/MAN05202.px", {"Eining": ["0"]}),
    "deaths": ("Faeddirdanir/danir/danir/MAN05210.px", {"Aldur": ["0", "1"], "Kyn": ["0"]}),
    "migration": ("buferlaflutningar/buferlaflmillilanda/MAN01400.px", {"Kyn": ["0"], "Ríkisfang": ["1"]}),
    "quarterly-population": ("mannfjoldi/1_yfirlit/arsfjordungstolur/MAN10001.px", {"Sveitarfélag": ["IS"]}),
    "quarterly-events": ("mannfjoldi/1_yfirlit/arsfjordungstolur/MAN10002.px",
                         {"Landsvæði": ["IS"], "Kyn og ríkisfang": ["0"]}),
    "foreign-citizens": ("mannfjoldi/3_bakgrunnur/Rikisfang/MAN04001.px", {}),
    "origin": ("mannfjoldi/3_bakgrunnur/Uppruni/MAN43000.px", {"Aldur": ["-1"], "Kyn": ["0"]}),
    "census": ("manntal/1_yfirlit/CEN9901.px", {"Aldursflokkar": ["TOTAL"]}),
}


def fetch(name):
    """One table as {(label, label, ...): value}, labels in the order of the table's own variables."""
    table, select = TABLES[name]
    query = {"query": [{"code": c, "selection": {"filter": "item", "values": v}} for c, v in select.items()],
             "response": {"format": "json-stat2"}}
    req = urllib.request.Request(API + table, data=json.dumps(query).encode(), headers={
        "Content-Type": "application/json", "User-Agent": "DataHub (+https://datahub.io)"})
    for attempt in range(5):
        try:
            raw = urllib.request.urlopen(req, timeout=120).read()
            break
        except urllib.error.HTTPError:
            raise  # a refusal is an answer: do not retry it
        except OSError:
            if attempt == 4:
                raise
            time.sleep(5)
    time.sleep(1)
    if "--archive" in sys.argv:
        (ROOT / "archive" / f"{name}.json").write_bytes(raw)
    d = json.loads(raw)
    labels = []
    for i in d["id"]:
        cat = d["dimension"][i]["category"]
        labels.append([cat["label"][k].strip() for k in sorted(cat["index"], key=cat["index"].get)])
    keys = list(itertools.product(*labels))
    assert len(keys) == len(d["value"]) == len(set(keys)), name
    return dict(zip(keys, d["value"]))


def write(name, rows):
    with open(ROOT / "data" / f"{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows({k: "" if v is None else v for k, v in r.items()} for r in rows)
    print(f"{name}: {len(rows)} rows")


def yearly():
    key, births, tfr = fetch("key-figures"), fetch("births"), fetch("fertility")
    deaths, mig = fetch("deaths"), fetch("migration")
    k = lambda y, unit: key[(str(y), unit)]
    b = lambda y, div: births.get((str(y), "Total live births", div))
    d = lambda y, age, unit="Number": deaths.get((str(y), age, unit, "Total"))
    m = lambda y, kind: mig.get(("Total", str(y), "Total", kind))
    years = sorted({int(y) for y, _ in key})
    assert years[0] == 1703 and years[1:] == list(range(1734, years[-1] + 1)) and years[-1] >= 2026, years[:3]
    assert k(1703, "Population 1 January") == 50358 and k(1734, "Population 1 January") is None
    # 1734 carries only a growth rate in the source, no population, so it is left out
    years = [1703] + list(range(1735, years[-1] + 1))
    rows = []
    for y in years:
        pop, change = k(y, "Population 1 January"), k(y, "Population increase")
        nxt = k(y + 1, "Population 1 January") if y > 1703 and y < years[-1] else None
        births_n, deaths_n = b(y, "Total live birhs"), d(y, "Total")  # "birhs" is the source's spelling
        natural, net, adj = (k(y, u) for u in ("Natural increase", "Net immigration", "Statistical adjustment"))
        assert pop and (nxt is None or nxt - pop == change), y
        if births_n and deaths_n and natural is not None:
            assert abs(births_n - deaths_n - natural) <= 1, y
        if net is not None:
            assert change == natural + net + (adj or 0), y
        # the key-figures table fills the latest year's parts a year late: take them from the event tables
        if natural is None and births_n and deaths_n:
            natural = births_n - deaths_n
        if net is None:
            net = m(y, "Net immigration")
        if m(y, "Immigration") is not None:
            assert m(y, "Immigration") - m(y, "Emigration") == m(y, "Net immigration"), y
            assert abs(m(y, "Net immigration") - net) <= 2, y
        rate = lambda n: round(n / ((pop + nxt) / 2) * 1000, 1) if n and nxt else None
        if deaths_n and nxt:
            assert abs(rate(deaths_n) - d(y, "Total", "Per 1,000 inhabitants")) < 0.11, y
        unmarried, infants = b(y, "Births to unmarried mothers"), d(y, "1st year")
        assert not births_n or ((unmarried or 0) <= births_n and (infants or 0) <= deaths_n if deaths_n else True), y
        fert = tfr.get((str(y), "Total fertility rate"))
        rows.append({"year": y, "population": pop, "population_change": change,
                     "population_change_percent": k(y, "Population increase, %"),
                     "births": births_n, "deaths": deaths_n, "natural_increase": natural,
                     "immigration": m(y, "Immigration"), "emigration": m(y, "Emigration"), "net_migration": net,
                     "statistical_adjustment": adj, "birth_rate": rate(births_n), "death_rate": rate(deaths_n),
                     "fertility_rate": fert, "births_to_unmarried_mothers": unmarried, "infant_deaths": infants})
    first = lambda c: next(r["year"] for r in rows if r[c] is not None)
    assert [first(c) for c in ("births", "deaths", "natural_increase", "net_migration", "immigration",
                               "statistical_adjustment")] == [1838, 1841, 1735, 1801, 1961, 1961]
    for c, start in (("births", 1838), ("deaths", 1841)):
        assert all(r[c] for r in rows if start <= r["year"] < years[-1] - 1), c
    write("population", rows)


def quarterly():
    pop, ev = fetch("quarterly-population"), fetch("quarterly-events")
    rows = []
    for q in sorted({q for q, _, _ in pop}):
        end = {"1": "03-31", "2": "06-30", "3": "09-30", "4": "12-31"}[q[-1]]
        p = lambda who: pop[(q, "Total", who)]
        e = lambda kind: ev.get((q, kind, "Total", "Total"))
        assert abs(p("Icelandic citizens") + p("Foreign citizens") - p("Total")) <= 20, q
        rows.append({"quarter_end": f"{q[:4]}-{end}", "population": p("Total"),
                     "icelandic_citizens": p("Icelandic citizens"), "foreign_citizens": p("Foreign citizens"),
                     "births": e("Births"), "deaths": e("Deaths"), "immigration": e("Immigration"),
                     "emigration": e("Emigration"), "net_migration": e("Net migration")})
    assert rows[0]["quarter_end"] == "2010-12-31" and len(rows) >= 64
    write("quarterly", rows)


def immigrants():
    fc, origin = fetch("foreign-citizens"), fetch("origin")
    o = lambda y, who: origin.get((str(y), "Total", who, "Total"))
    rows = {}
    for y in sorted({int(y) for y, _ in fc}):  # 1 December up to 1996, 1 January from 1998 (table note)
        assert y != 1997
        date = f"{y}-12-01" if y <= 1996 else f"{y}-01-01"
        rows[date] = {"date": date, "population": None, "foreign_citizens": fc[(str(y), "Number")],
                      "foreign_citizens_percent": fc[(str(y), "Percentage")]}
    for y in sorted({int(k[0]) for k in origin}):  # "1996" and "1997" are 1 December of the year before (table note)
        date = f"{y - 1}-12-01" if y <= 1997 else f"{y}-01-01"
        total, imm = o(y, "Total"), o(y, "Immigrant")
        parts = sum(v for k, v in origin.items() if k[0] == str(y) and k[2] != "Total")
        assert parts == total, (y, parts, total)
        rows[date].update(population=total, immigrants=imm, immigrants_percent=round(imm / total * 100, 1),
                          second_generation_immigrants=o(y, "Second generation immigrant"))
        assert abs(rows[date]["foreign_citizens"] / total * 100 - rows[date]["foreign_citizens_percent"]) < 0.11, date
    head = ["date", "population", "foreign_citizens", "foreign_citizens_percent", "immigrants", "immigrants_percent",
            "second_generation_immigrants"]
    out = [{h: rows[d].get(h) for h in head} for d in sorted(rows)]
    assert out[0]["date"] == "1950-12-01" and len(out) >= 45
    write("immigrants", out)


def census():
    c = fetch("census")
    rows = []
    for y in sorted({k[2] for k in c}):
        t, males, females = (c[(s, "Total", y)] for s in ("Total", "Males", "Females"))
        assert males + females == t, y
        rows.append({"year": int(y), "population": t, "males": males, "females": females})
    assert rows[0] == {"year": 1703, "population": 50358, "males": 22867, "females": 27491} and len(rows) >= 22
    write("census", rows)


if __name__ == "__main__":
    yearly()
    quarterly()
    immigrants()
    census()
