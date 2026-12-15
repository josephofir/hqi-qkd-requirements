"""Audit role eligibility across minimum question sets, using two source tables."""
import argparse
import csv
from collections import Counter
from itertools import combinations
from pathlib import Path

# Distinct labels and subclasses whose candidate sets are pairwise disjoint.
ROLE_CERTIFICATE = (
    "Project Managers", "Testbed Coordinators", "Application Architects",
    "Risk Analysts", "Blockchain Specialists", "Operations Managers",
)
COMMON_TOPICS = (
    "InteroperabilityQuality", "ResourceUtilization", "KeyManagementSystemDesign",
    "Scalability", "QuantumThreatProtection",
)
TOPIC_CERTIFICATE = {
    "combined": COMMON_TOPICS + ("Distance", "SystemInteroperability"),
    "explicit": COMMON_TOPICS + ("Latency",),
}
# Each set reaches every target and offers each role an item-level question.
WITNESSES = {
    "combined": "Q04 Q05 Q07 Q10 Q11 Q13 Q15 Q28 Q32 Q37 Q38 Q46 Q47",
    "explicit": "Q04 Q05 Q07 Q10 Q11 Q13 Q28 Q36 Q37 Q42 Q44 Q47",
}
# Each prefix starting at nine items reaches every available subclass.
ORDERED_GUIDES = {
    "combined": "Q04 Q07 Q13 Q15 Q28 Q38 Q45 Q46 Q47 Q10 Q05 Q37 Q11",
    "explicit": "Q04 Q07 Q11 Q13 Q28 Q36 Q42 Q44 Q47 Q10 Q05 Q37 Q01",
}
# Expected counts of distinct role labels in topic-only minimum sets.
EXPECTED = {
    ("combined", "all"): {5: 70, 6: 24},
    ("combined", "item"): {4: 38, 5: 44, 6: 12},
    ("explicit", "all"): {5: 336, 6: 160, 7: 16},
    ("explicit", "item"): {5: 336, 6: 160, 7: 16},
}


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def labels(questions, mapping):
    return set().union(*(mapping[q] for q in questions))


def providers(mapping):
    return {name: {q for q in mapping if name in mapping[q]}
            for name in labels(mapping, mapping)}


def enumerate_minima(topics):
    """Branch on an uncovered subclass with few candidate questions."""
    by_topic = providers(topics)
    order = sorted(by_topic, key=lambda t: (len(by_topic[t]), t))
    best = len(topics)
    solutions = set()

    def visit(chosen, reached):
        nonlocal best
        if len(reached) == len(order):
            if len(chosen) < best:
                best = len(chosen)
                solutions.clear()
            if len(chosen) == best:
                solutions.add(chosen)
            return
        if len(chosen) >= best:
            return
        missing = next(t for t in order if t not in reached)
        for q in sorted(by_topic[missing]):
            visit(chosen | {q}, reached | topics[q])

    visit(frozenset(), set())
    check(best == 9, "Minimum topic-only budget")
    return solutions


def joint_minimum(policy, topics, roles):
    by_topic, by_role = providers(topics), providers(roles)
    sets = ([by_role[t] for t in ROLE_CERTIFICATE] +
            [by_topic[t] for t in TOPIC_CERTIFICATE[policy]])
    check(all(sets), "Every lower-bound target needs at least one candidate")
    check(all(a.isdisjoint(b) for a, b in combinations(sets, 2)),
          "Each question must occur in at most one certificate set")
    witness = set(WITNESSES[policy].split())
    check(len(witness) == len(sets), "Upper and lower bounds must coincide")
    check(labels(witness, topics) == set(by_topic), "Subclass coverage")
    check(labels(witness, roles) == set(by_role), "Role eligibility")
    return len(sets)


def role_frontier(policy, topics, roles, minima, joint_bound):
    """Certify the maximum number of eligible roles at each question budget."""
    ordered = ORDERED_GUIDES[policy].split()
    target, available = set(providers(topics)), set(providers(roles))
    check(len(ordered) == len(set(ordered)) == 13 and set(ordered) <= set(topics),
          "Distinct recorded questions")
    check(frozenset(ordered[:9]) in minima, "Starting point among shortest guides")
    frontier = {}
    for budget in range(9, 14):
        chosen = ordered[:budget]
        check(labels(chosen, topics) == target, "Full reach at each budget")
        eligible = labels(chosen, roles)
        # Adding one question per missing role completes any full-topic guide.
        # Hence budget + (available - eligible) is at least the joint minimum.
        upper = min(len(available), budget + len(available) - joint_bound)
        check(len(eligible) == upper, "The constructed prefix attains the upper bound")
        check(("Operations Managers" in eligible) == (budget >= 10),
              "Operations eligibility from the tenth question")
        frontier[budget] = upper
    return frontier


def run(root):
    rows = [r for r in read(root / "evidence/instrument.csv") if r["kind"] == "primary"]
    questions = {r["id"] for r in rows}
    check(len(rows) == 47 and questions == {f"Q{i:02}" for i in range(1, 48)},
          "Primary question identifiers")
    check(Counter(r["role_source"] for r in rows) == {"item": 27, "section": 20},
          "Role provenance")
    links = read(root / "ontology/links.csv")
    check(Counter(r["basis"] for r in links) == {"explicit": 75, "context": 14},
          "Link types")
    check(len({(r["id"], r["class"]) for r in links}) == 89, "Distinct links")
    all_roles = {r["id"]: {name.strip() for name in r["roles"].split(",")} for r in rows}
    item_roles = {r["id"]: all_roles[r["id"]] if r["role_source"] == "item" else set()
                  for r in rows}
    check(set(providers(all_roles)) == set(providers(item_roles)) and
          len(providers(all_roles)) == 10, "Role vocabulary")
    check(len(providers(all_roles)["System Architects"]) == 44 and
          len(providers(item_roles)["System Architects"]) == 24, "Architect routing")
    print("Role labels: 10. Architect prompts: 24 direct and 20 inherited.")
    for policy, target_count in [("combined", 19), ("explicit", 17)]:
        topics = {q: set() for q in questions}
        for row in links:
            if policy == "combined" or row["basis"] == "explicit":
                topics[row["id"]].add(row["class"])
        check(len(providers(topics)) == target_count, "Reachable subclasses")
        mapping = providers(topics)
        check(topics["Q07"] == {"KeyManagement", "Resilience", "KeyManagementSystemDesign"},
              "Recorded Q07 coverage")
        check(topics["Q10"] == {"KeyManagement"} and topics["Q19"] == {"Resilience"},
              "Singleton topics of the two operations questions")
        check(mapping["Resilience"] == {"Q07", "Q19"}, "Resilience providers")
        if policy == "combined":
            check(mapping["KeyManagementSystemDesign"] == {"Q07", "Q43"} and
                  topics["Q43"] | topics["Q19"] == topics["Q07"], "Exchange proof")
        else:
            check(mapping["KeyManagementSystemDesign"] == {"Q07"}, "Explicit design provider")
        minima = enumerate_minima(topics)
        check(all("Q07" in selected for selected in minima), "Every minimum includes Q07")
        print(policy, "minimum sets of nine:", len(minima))
        for source, roles in [("all", all_roles), ("item", item_roles)]:
            counts = Counter(len(labels(s, roles)) for s in minima)
            check(counts == EXPECTED[policy, source], "Role distribution")
            routes = providers(roles)
            check(routes["Operations Managers"] == {"Q10", "Q19"} and
                  all(s.isdisjoint(routes["Operations Managers"]) for s in minima),
                  "Operations manager routes")
            check(routes["Project Managers"] == {"Q04"} and
                  routes["Testbed Coordinators"] == {"Q05"} and
                  all(len(s & {"Q04", "Q05"}) == 1 for s in minima) and
                  sum("Q04" in s for s in minima) * 2 == len(minima),
                  "Distinct routes for stakeholder communication")
            minimum = joint_minimum(policy, topics, roles)
            print(" ", source, "role counts:", dict(sorted(counts.items())),
                  "| joint minimum:", minimum)
            print(" ", source, "budget to maximum eligible roles:",
                  role_frontier(policy, topics, roles, minima, minimum))
        print("  witness:", WITNESSES[policy])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="Top level of the extracted supplement")
    run(parser.parse_args().root)
