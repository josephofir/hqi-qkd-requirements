#!/usr/bin/env python3
"""Sensitivity to archival agreement and to mandatory questions in the readiness model.

Run python structure.py from the decision directory using the standard Python library.
The optional --root argument selects another extracted copy of the supplementary archive.
"""
import argparse
import csv
from collections import Counter
from pathlib import Path
from unicodedata import normalize


def check(ok, label):
    if not ok:
        raise ValueError(label)


def read(base, name):
    with (base / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def normal(label):
    return "".join(c for c in normalize("NFKD", label.casefold()) if c.isalnum())


def archive(base):
    rows = read(base, "evidence/records.csv")
    check(len(rows) == len({r["record"] for r in rows}) == 48, "Record positions")
    same = set()
    agreed = set()
    high = set()
    for r in rows:
        key = int(r["record"])
        title = normal(r["archive_label"])
        if title and title == normal(r["appendix_e_label"]):
            same.add(key)
            if r["archive_year"] and r["archive_year"] == r["appendix_e_year"]:
                agreed.add(key)
        if r["score"] == "3":
            high.add(key)
    retained = high & agreed
    check((len(same), len(agreed), len(high)) == (10, 7, 26), "Archive agreement")
    check(retained == {1, 2, 7, 9, 49}, "Score-three agreement subset")
    print("ARCHIVAL AGREEMENT")
    print("Normalised labels", len(same), "of", len(rows))
    print("Label and year", len(agreed), "positions", *sorted(agreed))
    print("Score-three subset", len(retained), "of", len(high), "positions", *sorted(retained))
    counts = {r["code"]: r for r in read(base, "evidence/counts.csv")}
    for code, name, expected in [("T1", "Standardisation", (2, 5)),
                                 ("T2", "Deployment validation", (1, 5))]:
        total = int(counts[code]["denominator"])
        tagged = int(counts[code]["count"])
        check(total == len(high) and 0 <= tagged <= total, "Theme marginal")
        inside = len(retained)
        outside = total - inside
        # Enumerate every feasible assignment count inside the agreement subset.
        possible = [x for x in range(inside + 1) if 0 <= tagged - x <= outside]
        bounds = (max(0, tagged - outside), min(tagged, inside))
        check((min(possible), max(possible)) == bounds == expected, code)
        print(f"{name} | archived {tagged}/{total} | conditional range {bounds[0]}-{bounds[1]} of {inside}")
    print("These bounds assume one statement per score-three position and fixed historical theme totals.")
    print("Agreement concerns recorded labels and years, with bibliographic identity requiring separate verification.")


def readiness(base):
    items = read(base, "evidence/instrument.csv")
    prompts = {r["id"]: r for r in items if r["kind"] == "primary"}
    check(set(prompts) == {f"Q{i:02}" for i in range(1, 48)}, "Prompt scope")
    check(any(r["id"] == "F01" and r["kind"] == "follow-up" for r in items),
          "Readiness follow-up")
    classes = {r["class"] for r in read(base, "ontology/classes.csv")}
    links = read(base, "ontology/links.csv")
    check(len(classes) == 25 and len(links) == len({(r["id"],r["class"]) for r in links}) == 89,
          "Inventory size or duplicate mapping")
    check(Counter(r["basis"] for r in links) == {"explicit": 75, "context": 14}, "Mapping bases")
    for r in links:
        check(r["id"] in prompts and r["class"] in classes and r["cue"]
              and r["cue"] in prompts[r["id"]]["prompt"], "Mapping endpoint or source cue")
    cert = read(base, "ontology/certificate.csv")
    check(len(cert) == len(classes) and {r["class"] for r in cert} == classes, "Certificate scope")
    covers = read(base, "ontology/results/covers.csv")
    required = {"Q02", "Q37", "Q47"}
    print("\nREADINESS CONSTRAINT")
    print("The three mandatory primary prompts are Q02, Q37 and Q47, with F01 counted separately.")
    for mode, label, size in [("all", "Combined", 19), ("explicit", "Explicit", 17)]:
        topics = {q: set() for q in prompts}
        for link in links:
            if mode == "all" or link["basis"] == "explicit":
                topics[link["id"]].add(link["class"])

        def covered(ids):
            return set().union(*(topics[q] for q in ids))

        target = covered(prompts)
        check(len(target) == size, "Target size")
        check(topics["Q02"] == topics["Q37"] == {"Security"}, "Repeated security topic")
        check(topics["Q47"] == {"PhysicalLayerDesign","InteroperabilityQuality","Throughput"},
              "Optical evidence topics")
        # A nonnegative certificate bounds the mass covered by any selected prompt.
        weights = {r["class"]: int(r[mode]) for r in cert}
        check(all(w >= 0 and (w == 0 or c in target) for c,w in weights.items()), "Certificate support")
        mass = sum(weights.values())
        capacity = max(sum(weights[c] for c in row) for row in topics.values())
        check((mass, capacity) == (17, 2), "Certificate mass or capacity")
        lower = (mass + capacity - 1) // capacity
        stored = [r for r in covers if r["basis"] == mode and r["method"] == "exact"]
        check(len(stored) == 1, "Exact cover record")
        ids = stored[0]["ids"].split()
        witness = set(ids)
        check(len(ids) == len(witness) == lower == int(stored[0]["size"]) == 9 and
              witness <= prompts.keys() and covered(witness) == target, "Full lower-bound witness")
        # Every constrained cover can shed Q37 because the required Q02 covers its topic.
        check(topics["Q37"] <= covered(required - {"Q37"}), "Redundant topic condition")
        constrained_lower = lower + 1
        extended = witness | required
        check(extended == witness | {"Q37"} and len(extended) == constrained_lower == 10
              and covered(extended) == target, "Constrained upper-bound witness")
        protected = {"Q01","Q03"}
        if mode=="all":
            check({q for q in prompts if "SystemInteroperability" in topics[q]} == {"Q15"},
                  "Forced interoperability question")
            check(topics["Q01"] == topics["Q03"] == {"IntegrationArchitecture"}
                  and topics["Q01"] <= topics["Q15"], "Redundancy after including Q15")
        else:
            check(not (topics["Q01"] or topics["Q03"]), "Explicit mapping")
        check(all(r["CAT03"]=="0" or r["hqi_id"] in protected
                  for r in read(base, "macsec/topic_counts.csv")), "Key management prompt sources")
        check(len(witness | protected)==lower+2 and covered(witness | protected)==target,
              "Eleven-question cover including Q01 and Q03")
        print(f"  Full coverage preserving Q01 and Q03 | minimum {lower+2} |", *sorted(witness | protected))
        print(f"{label} | {len(target)} classes | mass {mass} | maximum per prompt {capacity}")
        print(f"  Open minimum {lower} |", *sorted(witness))
        print(f"  Readiness minimum {constrained_lower} |", *sorted(extended))
    print("The model treats readiness assessment and security evaluation as distinct consultation tasks.")
    print("The cost comparison counts primary prompts and leaves actual interview duration for field measurement.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="Supplement directory containing evidence and ontology")
    base = parser.parse_args().root
    archive(base)
    readiness(base)
    print("\nPASS")
