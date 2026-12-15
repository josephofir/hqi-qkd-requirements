"""Reproduce the MACsec interview comparison from aggregate counts and the HQI instrument."""
import argparse
import csv
from fractions import Fraction as F
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SPLIT = {"Q01": 9, "Q03": 11}  # Complete-turn matches, rechecked with --repository.
CASES = {"neither": set(), "Q01": {"Q01"}, "Q03": {"Q03"}, "both": set(SPLIT)}
WEIGHT = F(9, 10)


def read(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def counts(repo):
    topics = read("macsec/topic_counts.csv")
    full = {r["hqi_id"]: int(r["CAT03"]) for r in topics if int(r["CAT03"])}
    assert full == {"Q01": 11, "Q03": 11}
    cat, = [r for r in read("macsec/categories.csv") if r["id"] == "CAT03"]
    people = int(cat["participants"])
    assert cat["label"] == "Key management" and people == 13 and int(cat["units"]) == 27
    summary = read("macsec/source_alignment.csv")
    assert [(int(r["all_records"]), int(r["key_management_records"])) for r in summary] == [
        (166, sum(full.values())), (150, sum(SPLIT.values()))]
    if repo:
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(ROOT / "macsec"))
        import source_alignment as sa
        values = list(sa.source_counts(repo))
        for (n, totals), expected in zip(values, [(166, full), (150, SPLIT)], strict=True):
            assert (n, {q: k for q, (_, k) in totals.items() if k}) == expected
        raw = sa.read(repo / "Research Data Package/data/response_level_coding_clean.csv")
        groups = {q: {r["participant_id"] for r in raw if r["question_id"] == q
                      and sa.KM in map(str.strip, r["categories"].split(";"))} for q in full}
        assert {q: len(s) for q, s in groups.items()} == full
        assert len(groups["Q01"] & groups["Q03"]) == 9
        assert len(groups["Q01"] | groups["Q03"]) == people
        print("Verified Q01/Q03 counts of 11/11 and 9/11, with 13 distinct full-register contributors.")
    # Each participant contributes at most once per question. Count the union for both.
    return {"responses": [0, full["Q01"], full["Q03"], sum(full.values())],
            "contributors": [0, full["Q01"], full["Q03"], people],
            "complete_turn_responses": [0, SPLIT["Q01"], SPLIT["Q03"], sum(SPLIT.values())]}


def maximum(links, required, budget, chosen):
    ids = sorted(links)
    classes = sorted(set.union(*links.values()))
    n, m = len(ids), len(classes)
    # x selects questions, y credits covered subclasses. Maximise sum(y) at fixed size.
    a = np.array([[int(c in links[q]) for q in ids] for c in classes])
    lower = np.r_[[int(q in required | chosen) for q in ids], np.zeros(m)]
    upper = np.r_[[int(q not in CASES["both"] - chosen) for q in ids], np.ones(m)]
    result = milp(np.r_[np.zeros(n), -np.ones(m)], integrality=np.ones(n+m),
                  bounds=Bounds(lower, upper), options={"mip_rel_gap": 0},
                  constraints=[LinearConstraint(np.c_[-a, np.eye(m)], -np.inf, 0),
                               LinearConstraint(np.r_[np.ones(n), np.zeros(m)], budget, budget)])
    assert result.success and result.mip_gap < 1e-8
    witness = {q for q, x in zip(ids, result.x[:n]) if x > 0.5}
    assert required <= witness and len(witness) == budget and witness & CASES["both"] == chosen
    value = len(set.union(*(links[q] for q in witness)))
    assert abs(value + result.fun) < 1e-6
    return value


def interval(pair, pairs):
    # Compare every affine score with this score using exact rational arithmetic.
    x, y = pair
    low, high = F(0), F(1)
    for a, b in pairs:
        slope = (x - y) - (a - b)
        if slope > 0:
            low = max(low, (b - y) / slope)
        elif slope < 0:
            high = min(high, (b - y) / slope)
        elif b > y:
            return "", ""
    return (str(low), str(high)) if low <= high else ("", "")


def examples(links, roles):
    a = set("Q04 Q07 Q15 Q27 Q28 Q31 Q42 Q46 Q47".split())
    b = (a - {"Q15"}) | {"Q03"}
    c = (a - {"Q04", "Q15"}) | {"Q01", "Q03"}
    d = b | {"Q01"}
    guides = {"A": a, "B": b, "C": c, "D": d, "E": d | {"Q15"}}
    full = set.union(*links.values())
    eligible = set.union(*(roles[q] for q in a))
    assert len(eligible) == 5 and len(full) == 19
    for key, guide in guides.items():
        lost = {"SystemInteroperability"} if key in "BCD" else set()
        if key == "C":
            lost.add("StakeholderCommunication")
        assert full - set.union(*(links[q] for q in guide)) == lost
        omitted = {"Requirements Engineers", "Project Managers"} if key == "C" else set()
        assert set.union(*(roles[q] for q in guide)) == eligible - omitted
    return guides


def compute(values):
    roles = {r["id"]: set(map(str.strip, r["roles"].split(",")))
             for r in read("evidence/instrument.csv") if r["kind"] == "primary"}
    assert len(roles) == 47 and {q for q in roles if "Project Managers" in roles[q]} == {"Q04"}
    rows = []
    for coding, total in [("combined", 19), ("explicit", 17)]:
        links = {q: set() for q in roles}
        for r in read("ontology/links.csv"):
            if coding == "combined" or r["basis"] == "explicit":
                links[r["id"]].add(r["class"])
        assert len(set.union(*links.values())) == total
        guides = examples(links, roles) if coding == "combined" else {}
        for gate in ("Q31", "Q04 Q31"):
            required = set(gate.split())
            for size in (9, 10, 11):
                maxima = [maximum(links, required, size, inc) for inc in CASES.values()]
                extra = int(coding == "combined" and size == 9 and "Q04" in required)
                assert maxima == [total, total - (size == 9), total - (size == 9),
                                  total - (11 - size) - extra]
                for unit, num in values.items():
                    points = [(F(c, total), F(k, num[-1])) for c, k in zip(maxima, num)]
                    scores = [WEIGHT*x + (1-WEIGHT)*y for x, y in points]
                    winners = {label for label, s in zip(CASES, scores) if s == max(scores)}
                    if size == 9:
                        expected = {"Q01", "Q03"}
                        if unit == "complete_turn_responses":
                            expected = {"Q03"}
                        elif unit == "responses":
                            if coding == "explicit":
                                expected = {"neither"}
                            elif gate == "Q31":
                                expected = {"both"}
                        assert winners == expected
                    for i, (label, inc) in enumerate(CASES.items()):
                        x, y = points[i]
                        efficient = not any(a >= x and b >= y and (a, b) != (x, y) for a, b in points)
                        low, high = interval((x, y), points)
                        assert bool(low and F(low) <= WEIGHT <= F(high)) == (label in winners)
                        tags = [key for key, g in guides.items() if len(g) == size and required <= g
                                and g & CASES["both"] == inc]
                        for key in tags:
                            assert len(set.union(*(links[q] for q in guides[key]))) == maxima[i]
                        rows.append([coding, gate, size, label, unit, maxima[i], total, num[i],
                                     num[-1], int(efficient), low, high, int(label in winners), " ".join(tags)])
    assert len(rows) == 144 and set("ABCDE") <= {r[-1] for r in rows}
    return rows


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, help="Authorised checkout of the pinned MACsec repository")
    parser.add_argument("--export", type=Path, help="Write a separate CSV copy for comparison")
    args = parser.parse_args()
    header = "coding,mandatory,budget,inclusion,unit,subclasses,reachable,matched,denominator,nondominated,weight_min,weight_max,optimal_at_0.90,example".split(",")
    table = [header] + [list(map(str, row)) for row in compute(counts(args.repository))]
    if args.export:
        with args.export.open("w", encoding="utf-8", newline="") as out:
            csv.writer(out, lineterminator="\n").writerows(table)
    with (HERE / "macsec_choice.csv").open(encoding="utf-8", newline="") as stream:
        assert list(csv.reader(stream)) == table
    print("Verified 48 integer programmes, 144 scoring comparisons and five illustrative selections.")


if __name__ == "__main__":
    main()
