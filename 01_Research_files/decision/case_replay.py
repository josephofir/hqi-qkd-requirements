"""Compare all tied covers with historical records from the later MACsec corpus."""
from collections import Counter
from pathlib import Path
from itertools import combinations
from operator import or_
from functools import reduce
import argparse
import csv
import hashlib
import math

HERE = Path(__file__).resolve().parent
SHA256 = "9069e379bf7b71de4d6773a01e60d91dd6c43ec744c8e741bbe9c6a60af87573"
LIMIT = 9


def read(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def union(xs):
    return reduce(or_, xs, 0)


def source_sets(raw, counts):
    # Participant IDs and category sets remain in memory during this optional check.
    assert hashlib.sha256(raw.read_bytes()).hexdigest() == SHA256
    rows = read(raw)
    people = {r["participant_id"] for r in rows}
    assert len(rows) == 166 and len(people) == 20
    assert len({(r["participant_id"], r["question_id"]) for r in rows}) == 166
    groups = {q: {r["participant_id"] for r in rows if r["question_id"] == q}
              for q in counts}
    assert all(len(groups[q]) == int(counts[q]["responses"]) for q in counts)
    assert set().union(*groups.values()) == people
    for q in groups:
        group = [r for r in rows if r['question_id'] == q]
        assert sum('Key management' in r['categories'].split('; ') for r in group) == int(counts[q]['CAT03'])
    categories = {q: {name.strip() for r in rows if r["question_id"] == q
                        for name in r["categories"].split(";")} - {"unmapped"}
                  for q in counts}
    return groups, categories


def completions(other, mapping, budget, force):
    # Count all possible sets of nonrepresented questions by size and union.
    dp = [Counter() for _ in range(budget+1)]
    dp[int(force)][mapping["Q31"] if force else 0] = 1
    for q in sorted(other):
        if force and q == "Q31":
            continue
        for k in range(budget, int(force), -1):
            for mask, n in dp[k-1].items():
                dp[k][mask | mapping[q]] += n
    for k in range(int(force), budget+1):
        assert sum(dp[k].values()) == math.comb(len(other)-int(force),k-int(force))
    return dp


def enumerate_ties(items, counts, mapping, force, budget=LIMIT):
    # Enumerate every subset of represented questions and count possible completions.
    target = union(mapping.values())
    dp = completions(items-set(counts), mapping, budget, force)
    total = 0
    cache = {}
    ties = {}
    for h in range(min(len(counts),budget-int(force))+1):
        k = budget-h
        for selected in combinations(sorted(counts), h):
            total += sum(dp[k].values())
            missing = target ^ union(mapping[q] for q in selected)
            if (k,missing) not in cache:
                cache[k,missing] = sum(n for mask,n in dp[k].items()
                                       if mask & missing == missing)
            n = cache[k,missing]
            if n:
                ties[selected] = n
    assert total == math.comb(len(items)-int(force),budget-int(force))
    return ties


def verify_ties(ties, items, counts, masks, force, target):
    # Independently enumerate the small global minima and case-specific maximum-overlap family.
    required = frozenset(['Q31']) if force else frozenset()
    full = union(masks.values())
    observed = frozenset(counts)
    if target == "global":
        # Branch on uncovered classes, processing the scarcest classes first.
        classes = sorted({1 << i for i in range(full.bit_length()) if full & 1 << i},
                         key=lambda bit: sum(bool(bit & masks[q]) for q in items))
        candidates = {bit: [q for q in sorted(items) if masks[q] & bit] for bit in classes}
        solutions = set()
        seen = set()
        def visit(selected, reached):
            if selected in seen:
                return
            seen.add(selected)
            if reached == full:
                assert len(selected) == LIMIT
                solutions.add(selected)
            elif len(selected) < LIMIT:
                bit = next(b for b in classes if not reached & b)
                for q in candidates[bit]:
                    visit(selected | {q}, reached | masks[q])
        visit(required, union(masks[q] for q in required))
        assert Counter(tuple(sorted(s & observed)) for s in solutions) == ties
    else:
        # Direct enumeration over all historically represented prompts at the overlap limit.
        k = LIMIT - int(force)
        candidates = {s for s in combinations(sorted(observed),k)
                      if union(masks[q] for q in required.union(s)) == full}
        assert candidates == {s for s in ties if len(s)==k}
        assert candidates and all(ties[s]==1 for s in candidates)


def metrics(selected, counts, source):
    outputs = dict(prompts=len(selected),
                   records=sum(int(counts[q]["responses"]) for q in selected),
                   key_management=sum(int(counts[q]["CAT03"]) for q in selected))
    if source is not None:
        people, categories = source
        outputs["categories"] = len(set().union(*(categories[q] for q in selected)))
        outputs["contributors"] = len(set().union(*(people[q] for q in selected)))
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--supplement", type=Path,default=HERE.parent)
    parser.add_argument("--records", type=Path, help="Pinned response_level_coding_clean.csv")
    parser.add_argument("--export", type=Path, help="Destination for calculated aggregate rows")
    options=parser.parse_args()
    root=options.supplement
    instrument=read(root/"evidence/instrument.csv")
    items={r["id"] for r in instrument if r["id"].startswith("Q")}
    counts={r["hqi_id"]:r for r in read(root/"macsec/topic_counts.csv")
            if r["hqi_id"].startswith("Q")}
    assert len(items)==47 and len(counts)==12 and "Q31" not in counts
    assert all(q==r["topic"] for q,r in counts.items())
    source=source_sets(options.records,counts) if options.records else None
    base=metrics(counts,counts,source)
    assert (base["records"],base["key_management"])==(119,22)
    if source is not None:
        principal={r["label"] for r in read(root/"macsec/categories.csv") if r["id"]!="CAT09"}
        assert set().union(*source[1].values())==principal
        assert (base["categories"],base["contributors"])==(8,20)
    front=read(root/"decision/frontier.csv")
    scope=read(root/"decision/scope.csv")
    result=[]
    for code in ["combined","explicit"]:
        links=[r for r in read(root/"ontology/links.csv") if code=="combined" or r["basis"]=="explicit"]
        names=sorted({r["class"] for r in links})
        broad={q:union(1<<names.index(r["class"]) for r in links if r["id"]==q) for q in items}
        for target in ("global","case"):
            goal=union(broad.values()) if target=="global" else union(broad[q] for q in counts)
            masks={q:m&goal for q,m in broad.items()}
            n=goal.bit_count()
            assert n=={("global","combined"):19,("global","explicit"):17,
                       ("case","combined"):11,("case","explicit"):10}[target,code]
            for force in (False,True):
                gate="Q31" if force else "open"
                ties=enumerate_ties(items,counts,masks,force)
                verify_ties(ties,items,counts,masks,force,target)
                best=max(map(len,ties))
                if target=="global":
                    ref=next(r for r in front if r["coding"]==code and r["required"]==gate
                             and int(r["budget"])==LIMIT and int(r["covered"])==n)
                    assert best==int(ref["retained"])
                    assert tuple(sorted(set(ref["one_witness"].split())&set(counts))) in ties
                elif not force:
                    ref=next(r for r in scope if r["policy"]==code and int(r["budget"])==LIMIT
                             and int(r["reached"])==n)
                    assert best==int(ref["retained"])
                for tie in ["all","highest_overlap"]:
                    groups={s:c for s,c in ties.items() if tie=="all" or len(s)==best}
                    rows=[metrics(s,counts,source) for s in groups]
                    out=dict(coding=code,scope=target,targets=n,mandatory=gate,coverage_ties=tie,
                             guides=sum(groups.values()),distinct_intersections=len(groups))
                    for key in base:
                        out[key+"_min"]=min(r[key] for r in rows)
                        out[key+"_max"]=max(r[key] for r in rows)
                    out["guides_with_all_key_management_records"]=sum(
                        groups[s] for s,row in zip(groups,rows)
                        if row["key_management"] == base["key_management"])
                    out["guides_with_zero_key_management_records"]=sum(
                        groups[s] for s,row in zip(groups,rows)
                        if row["key_management"] == 0)
                    result.append(out)
    reference=read(HERE/"case_replay.csv")
    assert len(reference)==len(result)
    optional={"categories_min","categories_max","contributors_min","contributors_max"}
    for record,expected in zip(result,reference):
        assert set(record) == (set(expected) if source is not None else set(expected)-optional)
        assert all(str(val)==expected[key] for key,val in record.items())
    if options.export:
        if options.export.resolve()==HERE/"case_replay.csv":
            raise ValueError("Choose another destination for the recomputed results.")
        with options.export.open("w",encoding="utf8",newline="") as fout:
            writer=csv.DictWriter(fout,fieldnames=list(result[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(result)
    print(f"{len(result)} policies verified. Matched primary responses: {base['records']}.")
    print("Contributor and category counts verified from source." if source is not None else
          "Contributor and category counts require source-level replay.")


if __name__=="__main__":
    main()
