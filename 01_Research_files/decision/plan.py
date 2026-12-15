"""Select minimum question sets under explicit requirements on topics, roles and prompts.

Run python plan.py to verify plans.csv. Run python plan.py --write to regenerate it.
Each row describes a selection computed from the supplied question and role assignments.
"""
import argparse
import csv
import io
from functools import cache
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "decision/plans.csv"
COLUMNS = "policy roles readiness evidence link minimum greedy eligible matched ids greedy_ids".split()
READINESS = {"Q02", "Q37", "Q47"}
EVIDENCE = {"Q01", "Q03"}
LINK = {"Q31"}


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def covered(questions, mapping):
    return frozenset().union(*(mapping[q] for q in questions))


def solver(mapping):
    """Use the same targets and candidate questions for exact and greedy selection."""
    universe = covered(mapping, mapping)
    providers = {t: sorted(q for q in mapping if t in mapping[q]) for t in universe}
    order = sorted(universe, key=lambda t: (len(providers[t]), t))

    @cache
    def exact(missing):
        # Every completion must include a provider of the chosen uncovered target.
        # Its inclusion removes all targets supplied by that question from the state.
        if not missing:
            return ()
        target = next(t for t in order if t in missing)
        candidates = []
        for q in providers[target]:
            suffix = exact(missing - mapping[q])
            candidates.append(tuple(sorted((q, *suffix))))
        return min(candidates, key=lambda ids: (len(ids), ids))

    def select(required):
        remaining = universe - covered(required, mapping)
        optimum = tuple(sorted((*required, *exact(remaining))))
        greedy = set(required)
        while remaining:
            q = min(mapping, key=lambda item: (-len(remaining & mapping[item]), item))
            check(remaining & mapping[q], "Greedy selection must cover a new target")
            greedy.add(q)
            remaining = remaining - mapping[q]
        for ids in (optimum, greedy):
            check(len(ids) == len(set(ids)) and required <= set(ids), "Mandatory questions")
            check(covered(ids, mapping) == universe, "Complete coverage")
        check(len(optimum) <= len(greedy), "Exact minimum compared with greedy selection")
        return optimum, tuple(sorted(greedy))

    return select


def plans():
    primary = [r for r in read("evidence/instrument.csv") if r["kind"] == "primary"]
    roles = {r["id"]: {"role:" + v.strip() for v in r["roles"].split(",")} for r in primary}
    check(len(primary) == 47 and set(roles) == {f"Q{i:02}" for i in range(1, 48)},
          "Primary instrument identifiers")
    check(len(covered(roles, roles)) == 10, "Eligible roles including section assignments")
    counts = {r["hqi_id"]: int(r["CAT03"]) for r in read("macsec/topic_counts.csv")
              if r["hqi_id"] in roles}
    check(len(counts) == 12 and {q: n for q, n in counts.items() if n} == {"Q01": 11, "Q03": 11},
          "Key management records under primary identifiers")
    links = read("ontology/links.csv")
    for policy, reach in (("combined", 19), ("explicit", 17)):
        topics = {q: set() for q in roles}
        for row in links:
            check(row["basis"] in {"context", "explicit"}, "Mapping basis")
            if policy == "combined" or row["basis"] == "explicit":
                topics[row["id"]].add("topic:" + row["class"])
        check(len(covered(topics, topics)) == reach, "Reachable subclasses")
        for require_roles in (0, 1):
            targets = {q: topics[q] | roles[q] if require_roles else topics[q] for q in roles}
            select = solver(targets)
            for readiness, evidence, link in product((0, 1), repeat=3):
                required = set()
                for active, questions in ((readiness, READINESS), (evidence, EVIDENCE), (link, LINK)):
                    if active:
                        required.update(questions)
                ids, greedy = select(required)
                if not required:
                    expected = (13 if policy == "combined" else 12) if require_roles else 9
                    check(len(ids) == expected, "Unconstrained prompt choice")
                if not require_roles and not link and readiness:
                    check(len(ids) == (12 if evidence else 10), "Readiness constraint")
                eligible = len(covered(ids, roles))
                matched = sum(counts.get(q, 0) for q in ids)
                yield (policy, require_roles, readiness, evidence, link, len(ids), len(greedy),
                       eligible, matched, " ".join(ids), " ".join(greedy))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="regenerate the distributed CSV")
    args = cli.parse_args()
    rows = list(plans())
    check(len(rows) == len({r[:5] for r in rows}) == 32, "All combinations")
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(rows)
    data = buf.getvalue().encode("utf-8")
    if args.write:
        OUTPUT.write_bytes(data)
    check(OUTPUT.read_bytes() == data, "Distributed plans.csv differs from recomputed results")
    print("Verified 32 plans from the instrument, ontology links and primary topic counts.")
    print("Greedy selection reached the exact minimum in", sum(row[5] == row[6] for row in rows), "of 32 settings.")


if __name__ == "__main__":
    main()
