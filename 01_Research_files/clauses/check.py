"""Inspect the trace from each selected ETSI topic to its possible interview route."""
import argparse
import csv
from pathlib import Path
import re
from collections import Counter

HERE = Path(__file__).resolve().parent


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def tokens(text):
    return re.findall(r"[a-z0-9]+", text.casefold())


def match(text, phrase):
    sequence, target = tokens(text), tokens(phrase)
    return bool(target) and any(sequence[i:i+len(target)] == target
                                for i in range(len(sequence)-len(target)+1))


def strip_examples(text):
    # Remove all balanced parenthetical material, including nested parentheses.
    while re.search(r"\([^()]*\)", text):
        text = re.sub(r"\([^()]*\)", " ", text)
    return text


def find_hits(prompts, indicators, omit=False):
    matches = []
    for identifier, text in prompts.items():
        if omit:
            text = strip_examples(text)
        if any(match(text, phrase) for phrase in indicators):
            matches.append(identifier)
    return sorted(matches)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--supplement", type=Path, default=HERE.parent,
                        help="Root containing the evidence and ontology directories")
    parser.add_argument("--inspect", help="Print one detailed trace, for example EO06")
    parser.add_argument("--topics", type=Path, default=HERE / "topics.csv",
                        help="Alternative indicator or route table for sensitivity checks")
    arg = parser.parse_args()
    rows = read(arg.topics)
    guide = read(arg.supplement / "evidence" / "instrument.csv")
    probes = read(arg.supplement / "ontology" / "additional_probes.csv")
    mappings = read(arg.supplement / "ontology" / "links.csv")
    questions = {x["id"]: x["prompt"] for x in guide}
    extra = {x["id"]: x["proposed_probe"] for x in probes}
    require(len(guide) == len(questions) == 51, "Verify the original guide length.")
    require(set(questions) == {f"Q{x:02d}" for x in range(1, 48)} |
            {f"F{x:02d}" for x in range(1, 5)}, "Verify the guide identifiers.")
    require(len(probes) == len(extra) == 6 and
            set(extra) == {f"N{x:02d}" for x in range(1, 7)}, "Verify the six proposed probes.")
    require([row["group"] for row in rows] == [f"EO{x:02d}" for x in range(1, 13)],
            "Verify the twelve ordered group identifiers.")
    if arg.inspect:
        require(arg.inspect in {r["group"] for r in rows}, "Select an identifier from EO01 through EO12.")
    require(match("key_IDs", "key ids") and not match("post-quantum", "quant"),
            "Token matching self-test failed.")
    require(not match(strip_examples("Note (such as TLS)."), "TLS"), "Parenthesis self-test failed.")
    traces, routes = [], Counter()
    for row in rows:
        gid, prompt, cls, cue = (row[k] for k in ("group", "entry_id", "entry_class", "entry_cue"))
        require(all(row[k] for k in ("clause", "pages", "topic", "rationale", "interpretation",
                                      "indicators", "proposed_question", "requested_evidence")), gid)
        if prompt:
            require(prompt.startswith("Q") and cue in questions[prompt], gid + " prompt cue mismatch")
            pairs = [m for m in mappings if (m["id"], m["class"], m["cue"]) == (prompt, cls, cue)]
            require(len(pairs) == 1, gid + " archived question mapping mismatch")
            basis = pairs[0]["basis"]
        else:
            require(not cue and not cls, gid + " standalone specification route")
            basis = "specification"
        routes[basis] += 1
        phrases = row["indicators"].split("|")
        require(all(tokens(p) for p in phrases), gid + " empty lexical indicator")
        full = find_hits(questions, phrases)
        shortened = find_hits(questions, phrases, True)
        new = find_hits(extra, phrases)
        traces.append((gid, full, shortened, new))
        if arg.inspect == gid:
            print(gid, row["topic"], "ETSI GS QKD 014 V1.1.1", row["clause"], "pp.", row["pages"])
            print("Clause interpretation:", row["interpretation"])
            print("Selected entry:", prompt, cls, basis, questions.get(prompt, "Direct specification review"))
            print("Reason:", row["rationale"])
            print("Proposed follow-up:", row["proposed_question"])
            print("Suggested evidence:", row["requested_evidence"])
            for key in full + new:
                print("Indicator in", key, questions.get(key) or extra[key])
        elif not arg.inspect:
            print(f"{gid} {prompt or 'spec'} link_basis={basis:14s} original={full} shortened={shortened} probes={new}")
    if arg.topics.resolve() == (HERE / "topics.csv").resolve():
        expected = [(gid, full, stripped, probe) for gid, full, stripped, probe in traces
                    if full or stripped or probe]
        require(expected == [("EO03", [], [], ["N05"]), ("EO06", ["Q01"], [], [])],
                f"Review changed indicator matches: {expected}")
        require(routes == {"explicit": 8, "context": 1, "specification": 3}, str(routes))
    print("Route counts by existing link basis:", dict(routes))
    print("Matched groups [original, stripped, N01–N06]:", [sum(bool(row[i]) for row in traces) for i in (1, 2, 3)])
    print("PASS")


if __name__ == "__main__":
    main()
