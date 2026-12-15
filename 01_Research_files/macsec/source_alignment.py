"""Assess how transcript alignment affects aggregate results for two coverage targets.

Use --repository only with an authorised local copy of the cited MACsec archive.
The default run checks aggregate constraints and guide structure, leaving restricted
source verification to the optional mode. Both modes report grouped counts only.
"""
import argparse
import csv
import hashlib
import itertools
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVISION = "60b8fe984d72c3f56f2f579f42dda9110cd239af"
TRANSCRIPT = "controlled_source/Transcripts.docx"
MANIFEST_TRANSCRIPT = "b8314f42338fad1efc5ef0526814c52e2eb536a6347963ff46050c79a4ce5b96"
DIGESTS = {
    "MANIFEST.csv": "74457c0862997c7a572d7aa55ba8eedda7f97f898a05c49ea00fe159f1dfae53",
    TRANSCRIPT: "ceda706e549520d25396a977ec1b338de3a2925ad226df86998519043daec5ba",
    "data/response_matrix_clean.csv": "da44e0e748478b04c6b04a1e2d52c88364c7930fa1c386514149ff38bdacb358",
    "data/response_level_coding_clean.csv": "9069e379bf7b71de4d6773a01e60d91dd6c43ec744c8e741bbe9c6a60af87573",
    "data/open_coding_appendix_clean.csv": "022a0c24623a2fc4901462f4711272fce7916c4d4ef5477f7d531a1e436cb6bb",
    "data/coding_validation_register.csv": "f5f52be7d0a52676ff2bd56c2842e6eb32ca354dfedb66d16a649908b5cddfe3",
}
KM = "Key management"

def check(value, message):
    if not value:
        raise ValueError(message)

def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

def tokens(text):
    return tuple(re.findall("[a-z0-9]+", text.casefold()))

def contains_turns(turns, target):
    # A state is the length of a matched prefix. Each turn can be skipped
    # or appended in full, once only, in the original order.
    prefixes = {0}
    for turn in turns:
        prefixes |= {i + len(turn) for i in prefixes if target[i:i + len(turn)] == turn}
    return bool(target) and len(target) in prefixes

def source_counts(repo):
    root = repo / "Research Data Package"
    for path, digest in DIGESTS.items():
        check(hashlib.sha256((root / path).read_bytes()).hexdigest() == digest,
              "Source file differs from pinned bytes for " + path + " at " + REVISION)
    manifest = {r["relative_path"]: r for r in read(root / "MANIFEST.csv")}
    check(manifest[TRANSCRIPT]["sha256"] == MANIFEST_TRANSCRIPT and
          int(manifest[TRANSCRIPT]["size_bytes"]) == 40390 and
          (root / TRANSCRIPT).stat().st_size == 41393, "Transcript version comparison")
    for path, digest in DIGESTS.items():
        if path.startswith("data/"):
            check(manifest[path]["sha256"] == digest, "Unexpected CSV version")

    word = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(root / TRANSCRIPT) as archive:
        document = ET.fromstring(archive.read("word/document.xml"))
    turns = defaultdict(list)
    for p in document.iter(word + "p"):
        text = "".join(t.text or "" for t in p.iter(word + "t")).strip()
        match = re.fullmatch(r"(P[0-9]{2}):\s*(.*)", text)
        if match:
            turns[match[1]].append(tokens(match[2]))
    check(len(turns) == 20 and sum(map(len, turns.values())) == 258, "Respondent turns")

    key = lambda r: (r["participant_id"], r["question_id"])
    matrix = read(root / "data/response_matrix_clean.csv")
    register = read(root / "data/response_level_coding_clean.csv")
    answers = {key(r): tokens(r["response_text"]) for r in matrix}
    check(len(answers) == len(matrix) == len(register) == 166 and
          set(answers) == set(map(key, register)), "Unique matrix keys")
    identifiers = {speaker for speaker, _ in answers}
    q06_identifiers = {speaker for speaker, topic in answers if topic == "Q06"}
    check(len(identifiers) == 20 and q06_identifiers == identifiers == set(turns),
          "Q06 represents every participant identifier in the complete register")
    print("Q06 matches all 20 participant identifiers in the complete register.")
    aligned = {k for k, answer in answers.items() if contains_turns(turns[k[0]], answer)}
    for keys, expected in [(set(answers), (166,35,17,5,17)),(aligned,(150,32,17,5,17))]:
        codes={key(r):set(map(str.strip,r["categories"].split(";"))) for r in register if key(r) in keys}
        sec={k for k,v in codes.items() if "Security infrastructure" in v}
        perf={k for k,v in codes.items() if "Performance and latency" in v}
        follow={k for k in keys if k[1]=="F38A"}
        totals=(len(keys),len(sec),len(perf),len(sec & perf),len(follow))
        check(totals==expected and (sec & perf)<=follow, "F38A co-coding")
        print("Records, security infrastructure, performance and latency, joint, F38A:", totals)
    km = {key(r) for r in register if KM in map(str.strip, r["categories"].split(";"))}
    units = read(root / "data/open_coding_appendix_clean.csv")
    validation = read(root / "data/coding_validation_register.csv")
    audit = {r["coding_row_id"]: r for r in validation}
    check(len(units) == len(audit) == len(validation) == 461 and
          {u["coding_row_id"] for u in units} == set(audit) and
          set(map(key, units)) == set(answers), "Meaning-unit coverage")
    check({key(u) for u in units if u["requirement_category"] == KM} == km,
          "Key management label agreement")
    combined = {p: " " + " ".join(itertools.chain.from_iterable(seq)) + " "
                for p, seq in turns.items()}
    present = 0
    km_present = 0
    for u in units:
        r = audit[u["coding_row_id"]]
        check((key(u), u["code_id"], u["requirement_category"], u["exact_source_excerpt"])
              == (key(r), r["assigned_code_id"], r["requirement_category"], r["exact_source_excerpt"]),
              "Unit comparison with validation register")
        phrase = " " + " ".join(tokens(u["exact_source_excerpt"])) + " "
        check(phrase in " " + " ".join(answers[key(u)]) + " ", "Excerpt-to-matrix comparison")
        match = phrase in combined[u["participant_id"]]
        present += match
        if u["requirement_category"] == KM:
            km_present += match
    check((present, km_present, sum(u["requirement_category"] == KM for u in units))
          == (450, 27, 27), "Excerpt-to-transcript comparison")
    print("Transcript differs from manifest. Normalised excerpt matches: 450/461, including 27/27 for key management.")

    for subset in (set(answers), aligned):
        counts = {}
        for q in {topic for _, topic in subset if topic.startswith("Q")}:
            keys = {k for k in subset if k[1] == q}
            counts[q] = (len(keys), len(keys & km))
        check(sum(n for _, n in counts.values()) == len(subset & km), "Primary key management records")
        yield len(subset), counts

def guide_sets(primary):
    mapping = defaultdict(set)
    for row in read(HERE.parent / "ontology" / "links.csv"):
        mapping[row["id"]].add(row["class"])
    reach = lambda guide: set().union(*(mapping[q] for q in guide))
    classes = reach(mapping)
    scope = reach(primary)
    check((len(mapping), len(classes), len(primary), len(scope)) == (47, 19, 12, 11), "Coverage targets")
    candidates = {c: {q for q in mapping if c in mapping[q]} for c in classes}
    visited, full = set(), set()

    def search(guide, missing):
        if guide in visited:
            return
        visited.add(guide)
        if not missing:
            check(len(guide) == 9, "Minimum size")
            full.add(guide)
        elif len(guide) < 9:
            target = min(missing, key=lambda c: (len(candidates[c]), c))
            for q in candidates[target]:
                search(guide | {q}, missing - mapping[q])

    search(frozenset(), classes)
    case = {frozenset(s) for s in itertools.combinations(sorted(primary), 9) if reach(s) == scope}
    common = frozenset("Q02 Q04 Q05 Q06 Q08 Q38 Q45".split())
    pair = [common | set(qs.split()) for qs in ("Q01 Q03", "Q11 Q16")]
    check(len(full) == 94 and len(case) == 44 and all(g in case for g in pair), "Guide enumeration")
    check(all("Q06" in g for g in case) and primary["Q06"][0] == 20,
          "Q06 occurs in all 44 application guides and has 20 full-register records")
    return full, case, pair

def evaluate(total, counts, guides):
    full, case, pair = guides
    def measure(guide):
        return tuple(sum(counts[q][i] for q in guide if q in counts) for i in (0, 1))
    primary, km = measure(counts)
    g = [measure(s) for s in full]
    a = [measure(s) for s in case]
    instrument = read(HERE.parent / "evidence/instrument.csv")
    roles = {r["id"]: set(r["roles"].split(", ")) for r in instrument}
    direct = {r["id"] for r in instrument if r["role_source"] == "item"}
    def labels(sel):
        return frozenset().union(*(roles[q] for q in sel))
    check(all(labels(g) == labels(g & direct) for g in case),
          "Direct assignments preserve the eligible role set for every application guide")
    group_sizes = sorted(Counter(labels(g) for g in case).values())
    check(group_sizes == [1, 1, 3, 13, 13, 13] and
          sum(n * (n - 1) // 2 for n in group_sizes[-3:]) == 234,
          "The three largest eligibility groups supply 234 of the 237 pairs")
    check(tuple(len(labels(sel)) for sel in pair) == (6, 7), "Roles for the two labelled guides")
    equal_role_pairs = [(left,right) for left,right in itertools.combinations(case,2) if labels(left)==labels(right)]
    direct_pairs = {(left, right) for left, right in itertools.combinations(case, 2)
                    if labels(left & direct) == labels(right & direct)}
    check(len(direct_pairs) == 237 and direct_pairs == set(equal_role_pairs),
          "The same 237 pairs have identical eligible roles under both assignment rules")
    gaps = [(abs(measure(l)[0]-measure(r)[0]),abs(measure(l)[1]-measure(r)[1])) for l,r in equal_role_pairs]
    check(len(gaps)==237 and min(n for n,_ in gaps)==0, "Role-matched pairs")
    return (total, primary, total-primary, km, len(g), min(g)[0], max(g)[0],
            sum(n == 0 for _, n in g), len(a), min(a)[0], max(a)[0],
            sum(n == km for _, n in a), sum(n == 0 for _, n in a),
            *measure(pair[0]), *measure(pair[1]), len(gaps), sum(n>0 for n,_ in gaps),
            max(n for n,_ in gaps), sum(k==km for _,k in gaps))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, help="Authorised local MACsec checkout at " + REVISION)
    args = parser.parse_args()
    table = read(HERE / "source_alignment.csv")
    check([r["population"] for r in table] == ["coding_register", "complete_turn_matches"], "Population labels")
    ref = [tuple(int(v) for k, v in r.items() if k != "population") for r in table]
    topics = read(HERE / "topic_counts.csv")
    primary = {r["hqi_id"]: (int(r["responses"]), int(r["CAT03"]))
               for r in topics if r["topic"].startswith("Q")}
    guides = guide_sets(primary)
    check(evaluate(sum(int(r["responses"]) for r in topics), primary, guides) == ref[0], "Full register counts")
    a, b = ref
    check(b[:4] == (150, 108, 42, 20) and b[0] == b[1] + b[2], "Restricted denominators")
    check((b[4], b[7], b[8]) == (94, 94, 44) and b[11] + b[12] <= b[8], "Guide constraints")
    check(all(0 <= a[i]-b[i] <= a[1]-b[1] for i in (5, 6, 9, 10, 13, 15)) and
          all(b[9] <= b[i] <= b[10] for i in (13, 15)) and
          (b[14], b[16]) == (b[3], 0), "Restricted count bounds")
    check(a[17]==b[17]==237 and 0 <= b[18] <= b[17] and 0 <= b[19] <= b[10]-b[9]
          and 0 <= b[20] <= b[17], "Same-role pair bounds")
    print("Full guide results reproduced. Grouped bounds checked for the restricted subset.")
    print("All 44 application guides include Q06. Direct assignments preserve the same 237 role-matched pairs.")
    print("Role group sizes: 1, 1, 3, 13, 13, 13. The three largest groups contribute 234 pairs.")
    if args.repository:
        for (total, counts), expected in zip(source_counts(args.repository), ref, strict=True):
            check(set(counts) == set(primary), "Represented primary identifiers")
            check(evaluate(total, counts, guides) == expected, "Local source comparison")
        print("Both rows reproduced from the pinned sources, including 101 versus 72 and 20 versus zero.")
    else:
        print("Restricted membership and results require the authorised source mode.")

if __name__ == "__main__":
    main()
