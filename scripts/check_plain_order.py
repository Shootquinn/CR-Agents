"""Flag sentences out of plain order (Yoda order).

Each hit is a candidate for a reader to look at, not a FAIL. The repairs live in
supplements/writing-guides/structure.md, "Information order inside a sentence";
supplements/signs_of_ai_writing.md 6.5 names the tell category and points here.
This docstring is the one home of the tell list.

Rule table (the tell list)
--------------------------
| Rule | Fires on | Example that fires |
|---|---|---|
| FRONTED | Sentence opens with Under, Given, With, For, In the context of, While, or Although | "Under the stated limits, A sets B." |
| PASSIVE | is/are/was/were/be/been/being + a word ending in -ed | "The limits are printed in the text." |
| POINTER | amount of, level of, degree of, extent of | "a large amount of drift" |
| RIDDLE | only with, only if, only when | "It counts only with a date stated." |
| NEGATED | Sentence opens with No ... is/are/was/were, or with None of | "No row is a measured row." |
| CLEFT | Sentence opens with What ... is/are/was/were | "What drives the error is the gain." |
| CHAIN | Two or more of with, using, via in one sentence | "built with X, using Y" |
| THIS | Sentence opens with This/These/That/Those + a word absent from the previous sentence | "This effect is known." |

Two departures from the source tell list: the left-branching tell (many words
before the main verb) is not scripted, since it needs a parser; the
with/using/via threshold is two, not three. THIS also fires on "Those".

Sentence splitting: a sentence ends at . ! or ? followed by space and a capital,
digit, or opening quote. Fig., e.g., i.e., et al., and vs. do not end a
sentence. Headings, HTML comments, and code fences are skipped. List markers
and emphasis marks are removed before the sentence-initial rules run.

Locked spans (scripts/lockspans.py markers): hits inside a span go to the
Locked-span flags table and never count toward the FLAG total.

Usage:
    python scripts/check_plain_order.py FILE [--step N] [--report PATH]
        Writes the report to cr_scratch/step{N}_engineer_check_plain_order_{stem}.md.
        Exit 0 when the run completes (FLAG rows do not fail it), 2 on error
        or a malformed LOCKED marker.
    python scripts/check_plain_order.py --controls [--report PATH]
        Runs scripts/controls/plain_* against plain_expected.json.
        Exit 0 if every control matches, 1 otherwise.

Python 3.14; run with PYTHONIOENCODING=utf-8.
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lockspans import LockError, read_text, segments  # noqa: E402

HERE = Path(__file__).resolve().parent
CONTROLS = HERE / "controls"

RULES = ["FRONTED", "PASSIVE", "POINTER", "RIDDLE", "NEGATED", "CLEFT", "CHAIN", "THIS"]

FRONTED_RE = re.compile(r"^(Under|Given|With|For|In the context of|While|Although)\b")
PASSIVE_RE = re.compile(r"\b(is|are|was|were|be|been|being) \w+ed\b", re.I)
POINTER_RE = re.compile(r"\b(amount|level|degree|extent) of\b", re.I)
RIDDLE_RE = re.compile(r"\bonly (with|if|when)\b", re.I)
NEGATED_RE = re.compile(r"^(No\b.*?\b(is|are|was|were)\b|None of\b)")
CLEFT_RE = re.compile(r"^What\b.*?\b(is|are|was|were)\b")
CHAIN_RE = re.compile(r"\b(with|using|via)\b", re.I)
THIS_RE = re.compile(r"^(This|These|That|Those)\s+([A-Za-z][\w-]*)")

ABBREV = ("Fig.", "e.g.", "i.e.", "et al.", "vs.")
BOUNDARY_RE = re.compile(r"[.!?][\"”’)\]]*\s+(?=[\"“‘(\[]?[A-Z0-9])")
LEAD_RE = re.compile(r"^(\s*([-*+]|\d+[.)])\s+)?[\s*_`\"“‘(\[]*")
WORD_RE = re.compile(r"[A-Za-z][\w'-]*")


def split_sentences(text):
    """Return (offset, sentence) pairs."""
    out = []
    start = 0
    for m in BOUNDARY_RE.finditer(text):
        head = text[start:m.start() + 1]
        if head.endswith(ABBREV) or re.search(r"(^|\s)(e\.g|i\.e)\.$", head):
            continue
        out.append((start, text[start:m.start() + 1]))
        start = m.end()
    if text[start:].strip():
        out.append((start, text[start:]))
    return out


def paragraphs(lines, first_line):
    """Yield (line_number, paragraph_text) for prose blocks in a run of lines."""
    block, block_start, in_code = [], None, False
    for i, line in enumerate(lines):
        n = first_line + i
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        skip = in_code or s.startswith("#") or (s.startswith("<!--") and s.endswith("-->"))
        new_item = bool(re.match(r"^\s*([-*+]|\d+[.)])\s+", line))
        if not s or skip or new_item:
            if block:
                yield block_start, "\n".join(block)
            block, block_start = [], None
            if not s or skip:
                continue
        if block_start is None:
            block_start = n
        block.append(re.sub(r"<!--.*?-->", "", line))
    if block:
        yield block_start, "\n".join(block)


def check_sentence(sentence, prev_words):
    s = re.sub(r"\s+", " ", sentence).strip()
    head = LEAD_RE.sub("", s, count=1)
    head = re.sub(r"\*\*|__", "", head)
    hits = []
    if m := FRONTED_RE.match(head):
        hits.append(("FRONTED", m.group(0)))
    for m in PASSIVE_RE.finditer(s):
        hits.append(("PASSIVE", m.group(0)))
    for m in POINTER_RE.finditer(s):
        hits.append(("POINTER", m.group(0)))
    for m in RIDDLE_RE.finditer(s):
        hits.append(("RIDDLE", m.group(0)))
    if m := NEGATED_RE.match(head):
        hits.append(("NEGATED", m.group(0)[:40]))
    if m := CLEFT_RE.match(head):
        hits.append(("CLEFT", m.group(0)[:40]))
    chain = CHAIN_RE.findall(s)
    if len(chain) >= 2:
        hits.append(("CHAIN", ", ".join(w.lower() for w in chain)))
    if (m := THIS_RE.match(head)) and m.group(2).lower() not in prev_words:
        hits.append(("THIS", m.group(0)))
    return hits


def check_text(text):
    """Return (flags, locked_flags); each row is (line, rule, match, sentence)."""
    flags, locked = [], []
    prev_words = set()
    for span_id, first_line, lines in segments(text):
        for pstart, para in paragraphs(lines, first_line):
            for offset, sent in split_sentences(para):
                line = pstart + para.count("\n", 0, offset)
                for rule, match in check_sentence(sent, prev_words):
                    row = (line, rule, match, re.sub(r"\s+", " ", sent).strip())
                    (locked if span_id else flags).append(row + ((span_id,) if span_id else ()))
                prev_words = {w.lower() for w in WORD_RE.findall(sent)}
    return flags, locked


def counts(rows):
    c = {}
    for r in rows:
        c[r[1]] = c.get(r[1], 0) + 1
    return c


def render(target, flags, locked):
    c = counts(flags)
    out = [f"# check_plain_order.py: {target}", "",
           f"FLAG total: {len(flags)}. Locked-span flags: {len(locked)}.", "",
           "| Rule | Count |", "|---|---|"]
    out += [f"| {r} | {c.get(r, 0)} |" for r in RULES]
    out += ["", "## FLAG rows", "", "| Line | Rule | Match | Sentence |", "|---|---|---|---|"]
    out += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3].replace('|', '/')} |" for r in flags]
    out += ["", "## Locked-span flags", "", "| Span | Line | Rule | Match | Sentence |", "|---|---|---|---|---|"]
    out += [f"| {r[4]} | {r[0]} | {r[1]} | {r[2]} | {r[3].replace('|', '/')} |" for r in locked]
    return "\n".join(out) + "\n"


def run_controls():
    expected = json.loads((CONTROLS / "plain_expected.json").read_text(encoding="utf-8"))
    rows = []
    for name, exp in expected.items():
        flags, locked = check_text(read_text(CONTROLS / name))
        obs = {"flags": counts(flags), "locked": counts(locked)}
        want = {"flags": exp.get("flags", {}), "locked": exp.get("locked", {})}
        fmt = lambda d: (", ".join(f"{k} {v}" for k, v in sorted(d["flags"].items())) or "0") + (
            "; locked " + ", ".join(f"{k} {v}" for k, v in sorted(d["locked"].items())) if d["locked"] else "")
        rows.append((name, fmt(want), fmt(obs), "PASS" if obs == want else "FAIL"))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--controls", action="store_true")
    ap.add_argument("--step", default="1")
    ap.add_argument("--report")
    a = ap.parse_args(argv)
    try:
        if a.controls:
            rows = run_controls()
            lines = ["| Control | Expected | Observed | Result |", "|---|---|---|---|"]
            lines += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |" for r in rows]
            table = "\n".join(lines)
            print(table)
            if a.report:
                Path(a.report).write_text("# check_plain_order.py controls\n\n" + table + "\n", encoding="utf-8")
            return 0 if all(r[3] == "PASS" for r in rows) else 1
        if not a.file:
            ap.error("give FILE or --controls")
        flags, locked = check_text(read_text(a.file))
        rp = Path(a.report) if a.report else Path("cr_scratch") / f"step{a.step}_engineer_check_plain_order_{Path(a.file).stem}.md"
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(render(a.file, flags, locked), encoding="utf-8")
        print(f"FLAG total {len(flags)}; locked-span flags {len(locked)}; {counts(flags)}. Report: {rp}")
        return 0
    except LockError as e:
        print(f"error (malformed marker): {e}", file=sys.stderr)
        return 2
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
