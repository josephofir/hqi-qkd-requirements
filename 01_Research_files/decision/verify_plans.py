"""Check the offline guide data, reproduce each greedy choice and verify optima by integer programming."""
from pathlib import Path
from itertools import product
import csv, json, re
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

folder = Path(__file__).resolve().parent
def read(path):
    with (folder / path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def main():
    pages = (folder / "guide.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r'id="archive">(.+?)</script>', pages, re.S)[1])
    plans = read("plans.csv")
    questions = {q["id"]: q for q in read("../evidence/instrument.csv") if q["kind"] == "primary"}
    assert data == {"cases": plans, "items": questions}
    ids = sorted(questions)
    roles = {k: set(map(str.strip, questions[k]["roles"].split(","))) for k in ids}
    links = read("../ontology/links.csv")
    cat = {r["hqi_id"]: int(r["CAT03"]) for r in read("../macsec/topic_counts.csv") if r["topic"].startswith("Q")}
    assert {k:v for k,v in cat.items() if v} == {"Q01":11, "Q03":11}
    seen, gaps = set(), []
    for row in plans:
        mode = row["policy"]
        r, a, e, l = [int(row[f]) for f in ("roles", "readiness", "evidence", "link")]
        seen.add((mode, r, a, e, l))
        keep = ({"Q02","Q37","Q47"} if a else set()) | ({"Q01","Q03"} if e else set()) | ({"Q31"} if l else set())
        cover = {k: {v["class"] for v in links if v["id"] == k and (mode=="combined" or v["basis"]=="explicit")} for k in ids}
        if r:
            for k in ids:
                cover[k] |= {"role:"+name for name in roles[k]}
        universe = sorted(set().union(*cover.values()))
        assert len(universe) == (19 if mode=="combined" else 17) + 10*r
        x = np.array([[int(c in cover[k]) for k in ids] for c in universe])
        b = Bounds([int(k in keep) for k in ids], np.ones(len(ids)))
        sol = milp(np.ones(len(ids)), integrality=1, bounds=b, constraints=LinearConstraint(x,1,np.inf),
                   options={"mip_rel_gap":0})
        assert sol.success and abs(sol.fun-int(row["minimum"])) < 1e-7
        chosen = set(row["ids"].split())
        assert keep <= chosen and len(chosen) == int(row["minimum"])
        assert sorted(set().union(*(cover[k] for k in chosen))) == universe
        assert len(set().union(*(roles[k] for k in chosen))) == int(row["eligible"])
        assert sum(cat.get(k,0) for k in chosen) == int(row["matched"])
        g = np.array([k in keep for k in ids])
        while (x @ g == 0).any():
            gain = x[x @ g == 0].sum(axis=0)
            assert max(gain) > 0
            g[gain.argmax()] = True
        assert np.sum(g) == int(row["greedy"])
        assert [k for k,v in zip(ids,g) if v] == row["greedy_ids"].split()
        gaps.append(int(row["greedy"])-int(row["minimum"]))
    assert seen == set(product(["combined","explicit"], *([[0,1]]*4))) and len(plans)==32
    assert gaps.count(0)==25 and min(gaps)==0 and max(gaps)==2
    print("All 32 selections verified using a separate integer programming formulation.")

if __name__ == "__main__":
    main()
