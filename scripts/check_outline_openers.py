"""Check that each document paragraph opens with its outline topic sentence.

Rule: Every paragraph opens with its topic sentence from the outline
(method/tdd_method.md Prompt 2).

Inputs: an outline file and one or more document (section) files. When the
outline holds `<!-- file: NAME -->` lines, each document is checked against the
outline part whose NAME equals the document's file name; with no such lines the
whole outline is used.

Units compared: the first sentence of each outline paragraph (the topic
sentence) and the first sentence of each document paragraph. Skipped on both
sides: headings, image lines, figure and table caption lines ("Figure 1." /
"Table 2."), list items, table rows, code fences, HTML comments (one-line and
multi-line) and locked spans (scripts/lockspans.py markers). Bracket source
tags (any [..:..]) and trace comments are stripped before comparing.

Similarity: difflib SequenceMatcher ratio on lowercased word lists. The
outline and document sequences are aligned in order (a dynamic-programming
alignment that keeps pairs at or above the threshold); the paired openers pass.
Flags:
| Flag | Fires on |
|---|---|
| DIFFERS | A paragraph and an outline sentence sit in the same gap of the alignment, and the opener scores below the threshold |
| EXTRA | A paragraph whose opener has no outline sentence |
| MISSING | An outline sentence with no paragraph |
| NOTSAME | With --identical: a paired opener that is not word for word its cleaned outline sentence |
| PUNCT | An outline topic sentence (bracket tags, trace comments and APA multi-citation parentheticals stripped) holding a colon or semicolon; outline side only |

Usage:
    python -X utf8 scripts/check_outline_openers.py OUTLINE DOC [DOC ...] [--threshold 0.6]
        Prints file:line FLAG rows and a summary. Exit 0 pass, 1 flags,
        2 usage or a malformed LOCKED marker or a DOC with no outline part.
        --identical also flags NOTSAME on each paired opener that differs from its outline sentence.
    python -X utf8 scripts/check_outline_openers.py --controls
        Runs scripts/controls/openers_* against openers_expected.json.
        Exit 0 if every control matches, 1 otherwise.
"""

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lockspans import LockError, read_text, segments  # noqa: E402
from check_plain_order import split_sentences  # noqa: E402

HERE = Path(__file__).resolve().parent
CONTROLS = HERE / "controls"

FILE_RE = re.compile(r"^\s*<!--\s*file:\s*(\S+?)\s*-->\s*$")
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
TAG_RE = re.compile(r"\[[^\[\]]*[:;][^\[\]]*\]")
# APA 7 parenthetical with two or more citations: (Morley, 2023; Quinn, 2026). Its semicolons are not PUNCT.
_APA = r"[^();]*?,\s*(?:\d{4}[a-z]?|n\.d\.)(?:,\s*pp?\.\s*[\d–-]+)?"
APA_MULTI_RE = re.compile(rf"\((?:{_APA};\s*)+{_APA}\)")
WORD_RE = re.compile(r"\w+(?:['’.-]\w+)*")
SKIP_LINE_RE = re.compile(r"^(#|!\[|\||(Figure|Table|Fig\.)\s+[A-Z0-9]+[.:])")
ITEM_RE = re.compile(r"^([-*+]|\d+[.)])\s+")


def blank_comments(text):
    """Replace HTML comments with blank space, keeping line numbers."""
    return COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)


def openers(text, first_line=1):
    """Return (line, first_sentence) for each prose paragraph outside locked spans."""
    out = []
    for span_id, start, lines in segments(text):
        if span_id:
            continue
        body = blank_comments("\n".join(lines)).split("\n")
        block, bstart, in_code = [], None, False
        for i, line in enumerate(body + [""]):
            s = line.strip()
            if s.startswith("```"):
                in_code = not in_code
                s = ""
            skip = in_code or bool(SKIP_LINE_RE.match(s)) or bool(ITEM_RE.match(s))
            if not s or skip:
                if block:
                    out.append((bstart, first_sentence(" ".join(block))))
                block, bstart = [], None
                continue
            if bstart is None:
                bstart = start + i + first_line - 1
            block.append(s)
    return out


def clean(text):
    text = TAG_RE.sub("", text)
    text = re.sub(r"\*\*|__|`", "", text)
    text = re.sub(r"\s+([.,;:!?])", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def first_sentence(para):
    para = clean(para)
    sents = split_sentences(para)
    return sents[0][1].strip() if sents else para


def words(s):
    return [w.lower() for w in WORD_RE.findall(s)]


def similarity(a, b):
    return difflib.SequenceMatcher(None, words(a), words(b), autojunk=False).ratio()


def outline_part(outline_text, doc_name):
    """Return (first_line, text) of the outline part for doc_name, or None."""
    lines = outline_text.split("\n")
    marks = [(i, FILE_RE.match(l).group(1)) for i, l in enumerate(lines) if FILE_RE.match(l)]
    if not marks:
        return 1, outline_text
    for k, (i, name) in enumerate(marks):
        if name == doc_name:
            end = marks[k + 1][0] if k + 1 < len(marks) else len(lines)
            return i + 2, "\n".join(lines[i + 1:end])
    return None


def align(outl, doc, threshold, identical=False):
    """Return flag rows: (side, line, flag, score, outline_sentence, doc_sentence)."""
    n, m = len(outl), len(doc)
    sim = [[similarity(o[1], d[1]) for d in doc] for o in outl]
    best = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            take = 1 + sim[i][j] + best[i + 1][j + 1] if sim[i][j] >= threshold else -1
            best[i][j] = max(take, best[i + 1][j], best[i][j + 1])
    pairs, i, j = [], 0, 0
    while i < n and j < m:
        if sim[i][j] >= threshold and best[i][j] == 1 + sim[i][j] + best[i + 1][j + 1]:
            pairs.append((i, j))
            i, j = i + 1, j + 1
        elif best[i][j] == best[i + 1][j]:
            i += 1
        else:
            j += 1
    rows = []
    pi, pj = 0, 0
    for ai, aj in pairs + [(n, m)]:
        go, gd = list(range(pi, ai)), list(range(pj, aj))
        for k in range(max(len(go), len(gd))):
            if k < len(go) and k < len(gd):
                o, d = outl[go[k]], doc[gd[k]]
                rows.append(("doc", d[0], "DIFFERS", sim[go[k]][gd[k]], o[1], d[1]))
            elif k < len(gd):
                d = doc[gd[k]]
                rows.append(("doc", d[0], "EXTRA", 0.0, "", d[1]))
            else:
                o = outl[go[k]]
                rows.append(("outline", o[0], "MISSING", 0.0, o[1], ""))
        if identical and ai < n and outl[ai][1] != doc[aj][1]:
            rows.append(("doc", doc[aj][0], "NOTSAME", sim[ai][aj], outl[ai][1], doc[aj][1]))
        pi, pj = ai + 1, aj + 1
    return rows, len(pairs)


def check(outline_path, outline_text, doc_path, threshold, identical=False):
    part = outline_part(outline_text, Path(doc_path).name)
    if part is None:
        raise KeyError(f"{doc_path}: no <!-- file: {Path(doc_path).name} --> part in {outline_path}")
    first, text = part
    outl = openers(text, first)
    doc = openers(read_text(doc_path))
    rows, matched = align(outl, doc, threshold, identical)
    rows += [("outline", o[0], "PUNCT", 0.0, o[1], "") for o in outl if re.search(r"[:;]", APA_MULTI_RE.sub("", o[1]))]
    return rows, matched, len(outl), len(doc)


def counts(rows):
    c = {}
    for r in rows:
        c[r[2]] = c.get(r[2], 0) + 1
    return c


def fmt_row(outline_path, doc_path, r):
    where = f"{doc_path}:{r[1]}" if r[0] == "doc" else f"{outline_path}:{r[1]}"
    if r[2] in ("DIFFERS", "NOTSAME"):
        return f"{where} {r[2]} {r[3]:.2f} | outline: {r[4]} | doc: {r[5]}"
    if r[2] == "EXTRA":
        return f"{where} EXTRA | doc: {r[5]}"
    return f"{where} {r[2]} | outline: {r[4]}"


def run_controls():
    expected = json.loads((CONTROLS / "openers_expected.json").read_text(encoding="utf-8"))
    rows = []
    for name, exp in expected.items():
        outline = CONTROLS / exp["outline"]
        found, _, _, _ = check(outline, read_text(outline), CONTROLS / exp["doc"], exp.get("threshold", 0.6),
                             exp.get("identical", False))
        obs = counts(found)
        want = exp.get("flags", {})
        f = lambda d: ", ".join(f"{k} {v}" for k, v in sorted(d.items())) or "0"
        rows.append((name, f(want), f(obs), "PASS" if obs == want else "FAIL"))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", help="OUTLINE DOC [DOC ...]")
    ap.add_argument("--threshold", type=float, default=0.6)
    ap.add_argument("--controls", action="store_true")
    ap.add_argument("--identical", action="store_true")
    try:
        a = ap.parse_args(argv)
    except SystemExit:
        return 2
    try:
        if a.controls:
            rows = run_controls()
            print("| Control | Expected | Observed | Result |\n|---|---|---|---|")
            for r in rows:
                print(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |")
            return 0 if all(r[3] == "PASS" for r in rows) else 1
        if len(a.files) < 2:
            print("usage: check_outline_openers.py OUTLINE DOC [DOC ...] [--threshold T]", file=sys.stderr)
            return 2
        outline_path, docs = a.files[0], a.files[1:]
        outline_text = read_text(outline_path)
        total = 0
        summary = []
        for doc in docs:
            rows, matched, n_out, n_doc = check(outline_path, outline_text, doc, a.threshold, a.identical)
            for r in rows:
                print(fmt_row(outline_path, doc, r))
            c = counts(rows)
            total += len(rows)
            summary.append(f"{doc}: {len(rows)} flags (DIFFERS {c.get('DIFFERS', 0)}, EXTRA {c.get('EXTRA', 0)}, "
                           f"MISSING {c.get('MISSING', 0)}, NOTSAME {c.get('NOTSAME', 0)}, "
                           f"PUNCT {c.get('PUNCT', 0)}); {matched} matched of {n_out} outline / {n_doc} paragraphs")
        print("\nSummary (threshold %.2f):" % a.threshold)
        print("\n".join(summary))
        print(f"FLAG total: {total}")
        return 1 if total else 0
    except (LockError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
