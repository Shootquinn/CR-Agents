"""Flag text that does not obey ASD-STE100 Simplified Technical English (STE).

Each hit is a candidate for the writer to fix or squawk, not a FAIL. The writing
rules in our own words, with their STE rule numbers, are in
supplements/writing-guides/ste.md. This docstring is the one home of the rule list.

Word list: supplements/ste/ste_dictionary.json, the ASD-STE100 Issue 9
dictionary words (scripts/ste_extract.py writes them). --project PATH adds the
project's own ste_project.json, in the project directory: same schema, source
"project", plus squawked_by, manager_concurred (step id) and reason, one entry per
squawked word with Manager concurrence. An absent project file loads 0 project
words (the first step of a project has none yet); the report header prints
"Project words: N (PATH)" or "Project words: 0 (PATH absent)". --wordlist PATH reads a different file
in place of the dictionary (the controls use the synthetic fixture
scripts/controls/ste_fixture_wordlist.json). The dictionary is generated
locally and is not in the repo (ASD copyright). When it is absent or empty the
script exits 2 and prints how to make it: download the ASD-STE100 Issue 9 PDF to
the repo root, then run python scripts/ste_extract.py --pdf
ASD-STE100_ISSUE9.pdf --out supplements/ste/ste_dictionary.json.

Rule table
----------
| Rule | Fires on | Example that fires | STE rule |
|---|---|---|---|
| NOTAPPROVED | A word the list carries only as not approved; the match gives the approved alternatives | "Frobulate the pump." | 1.1, 1.6 |
| UNLISTED | A word not in the list at all (a technical noun or verb is a squawk candidate); also a word the list carries only as a not-approved verb when a determiner comes before it (match "WORD (technical-noun candidate)") | "Open the hatch." | 1.1, 1.5, 1.12 |
| POS | An approved word in a part of speech the list does not approve: a noun-only word after to, a modal or a subject pronoun; a verb-only word after a determiner | "The team must glorp the pump." | 1.2, 1.7 |
| ING | A word that ends in -ing and is not an approved entry (verb -ing forms) | "The pump is running." | 3.5 |
| CONTRACTION | n't, 're, 've, 'll, 'd, 'm, or 's after a pronoun (it's, that's, there's, let's ...) | "The pump can't start." | 4.2 |
| CLUSTER | 4 or more words in a row with no article, preposition, conjunction, pronoun, verb form or punctuation between them | "the water pump pressure sensor" | 2.1 |
| SEMICOLON | Any semicolon in prose (table cells included), except one between citations inside APA parentheses (APA_MULTI_RE from check_outline_openers.py) | "The pump stops; the valve closes." | 8.1 |
| LENGTH | A sentence over 25 words; over 20 in a numbered list item (procedural text). Text in parentheses counts as 1 word of its sentence and is counted again as a sentence of its own | | 6.3, 5.1, 8.5 |
| PARAGRAPH | A paragraph of more than 6 sentences | | 6.6 |

Words are matched in lowercase. An approved noun also matches its plural (-s,
-es, -ies); an approved verb or adjective matches only the forms the list gives
(so "measuring" is not a form of MEASURE). Matching order: a phrase in the
list (2 or more words, longest first), then a whole hyphenated word in the
list, then the single word; a hyphenated word not in the list is checked part
by part. Skipped: numbers and words that hold a digit, words of 2 or more capitals
(acronyms), capitalized words that do not open a sentence (proper nouns),
inline code, link targets, headings, HTML comments and code fences. A table row
is read cell by cell: each cell is a sentence and the row is not a paragraph.
Quoted text ("..." or curly double quotes) is a quotation of other words: it
counts as one word and its words are not checked (STE Rule 8.6).

The rules count words and look one word back; they do not parse. Known misses:
a noun-only word used as a verb with no to, modal or pronoun before it; a
cluster broken by an adjective the list carries as a verb form; a list phrase
split by punctuation or by an inflected word ("switched off"); a list phrase
whose headword carries a parenthesis is matched on its key word only. CLUSTER fires
on a run of unlisted technical nouns that a writer may squawk as one term.

Locked spans (scripts/lockspans.py markers): hits inside a span go to the
Locked-span flags table and never count toward the FLAG total.

Usage:
    python scripts/check_ste.py FILE [--step N] [--report PATH] [--project PATH] [--wordlist PATH]
        Writes the report to cr_scratch/step{N}_engineer_check_ste_{stem}.md.
        Exit 0 when the run completes (FLAG rows do not fail it), 2 on error,
        a missing word list or a malformed LOCKED marker.
    python scripts/check_ste.py --controls [--report PATH]
        Runs scripts/controls/ste_* against ste_expected.json with the fixture
        word list. Exit 0 if every control matches, 1 otherwise.

Python 3.14; run with PYTHONIOENCODING=utf-8.
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_plain_order import paragraphs, split_sentences  # noqa: E402
from check_outline_openers import APA_MULTI_RE  # noqa: E402
from lockspans import LockError, read_text, segments  # noqa: E402

HERE = Path(__file__).resolve().parent
CONTROLS = HERE / "controls"
DEFAULT_LIST = HERE.parent / "supplements" / "ste" / "ste_dictionary.json"
FIXTURE_LIST = CONTROLS / "ste_fixture_wordlist.json"

RULES = ["NOTAPPROVED", "UNLISTED", "POS", "ING", "CONTRACTION", "CLUSTER", "SEMICOLON", "LENGTH", "PARAGRAPH"]
MAX_DESCRIPTIVE, MAX_PROCEDURAL, MAX_PARAGRAPH, MAX_CLUSTER = 25, 20, 6, 3

APOS = "'’"
CONTRACTION_RE = re.compile(rf"\b\w+[{APOS}](?:t|re|ve|ll|d|m)\b|\b(?:it|that|there|here|what|who|he|she|let)[{APOS}]s\b", re.I)
TOKEN_RE = re.compile(rf"[A-Za-z0-9][A-Za-z0-9{APOS}-]*")
CODE_RE = re.compile(r"`[^`]*`")
PAREN_RE = re.compile(r"\(([^()]*)\)")
QUOTE_RE = re.compile(r"\"[^\"]+\"|\u201c[^\u201d]+\u201d")
LINK_RE = re.compile(r"\]\([^)]*\)|https?://\S+")
DETERMINERS = {"a", "an", "the", "every", "its", "their", "our", "your", "his", "her"}
VERB_CUES = {"to", "can", "must", "will", "do", "does", "did", "may", "should", "would", "could",
             "we", "you", "they", "i", "he", "she"}
NOT_VERB_ING = {"thing", "things", "string", "strings", "spring", "springs", "ceiling", "ceilings", "nothing",
                "something", "anything", "everything", "king", "ring", "rings", "wing", "wings"}
FUNCTION_POS = {"art", "prep", "conj", "pron"}


FIX = ("Download https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf to the repo root, then run "
       "python scripts/ste_extract.py --pdf ASD-STE100_ISSUE9.pdf --out supplements/ste/ste_dictionary.json")


class ListError(RuntimeError):
    """Word list absent or empty."""


def load_list(path, project=None):
    """Return {word: {"app": set(pos), "not": [(pos, alternatives)], "forms": set()}}."""
    p = Path(path)
    if not p.exists():
        raise ListError(f"dictionary missing: {p}. {FIX}")
    entries = json.loads(p.read_text(encoding="utf-8")).get("entries", [])
    if not entries:
        raise ListError(f"dictionary missing: {p} has no entries. {FIX}")
    n_project = 0
    if project and Path(project).exists():
        extra = json.loads(Path(project).read_text(encoding="utf-8")).get("entries", [])
        n_project = len(extra)
        entries = entries + extra
    words = {}
    for e in entries:
        w = words.setdefault(e["word"].lower(), {"app": set(), "not": [], "forms": set()})
        pos = set(re.split(r"\s*[,/]\s*", e["pos"]))
        if e["approved"]:
            w["app"] |= pos
            for f in e.get("forms", []):
                fw = words.setdefault(f.lower(), {"app": set(), "not": [], "forms": set()})
                fw["forms"] |= pos
        else:
            w["not"].append((e["pos"], e.get("alternatives", [])))
    words["\0max"] = max([len(k.split()) for k in words if " " in k] or [1])
    words["\0project"] = (n_project, str(project) if project else None)
    return words


def approved_pos(words, tok):
    """Return the set of approved parts of speech for a token (with noun plurals and listed forms)."""
    w = words.get(tok)
    out = set()
    if w:
        out |= w["app"] | w["forms"]
    for base in plural_bases(tok):
        b = words.get(base)
        if b and "n" in b["app"]:
            out.add("n")
    return out


def plural_bases(tok):
    out = []
    if tok.endswith("ies") and len(tok) > 4:
        out.append(tok[:-3] + "y")
    if tok.endswith("es") and len(tok) > 3:
        out.append(tok[:-2])
    if tok.endswith("s") and len(tok) > 2:
        out.append(tok[:-1])
    return out


def clean(sentence):
    s = CODE_RE.sub(" ", sentence)
    s = LINK_RE.sub("]", s)
    s = re.sub(r"<!--.*?-->", " ", s)
    s = re.sub(r"[*_]{1,2}", "", s)
    s = re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", s)
    return s


def tokens(s):
    return [m.group(0).strip(APOS + "-") for m in TOKEN_RE.finditer(s)]


def skip_token(tok, first):
    if any(c.isdigit() for c in tok):
        return True
    if sum(c.isupper() for c in tok) >= 2:
        return True
    return tok[0].isupper() and not first


def check_sentence(sentence, words, procedural):
    s = QUOTE_RE.sub(" QUOTED ", clean(sentence))
    hits = []
    for m in CONTRACTION_RE.finditer(s):
        hits.append(("CONTRACTION", m.group(0)))
    semi = APA_MULTI_RE.sub(" ", s)  # a semicolon between APA citations is part of the citation
    if ";" in semi:
        hits.append(("SEMICOLON", f"{semi.count(';')} semicolon(s)"))
    body = CONTRACTION_RE.sub(" ", s)
    spans = [(m.start(), m.end(), m.group(0).strip(APOS + "-")) for m in TOKEN_RE.finditer(body)]
    cap = MAX_PROCEDURAL if procedural else MAX_DESCRIPTIVE
    # Text in parentheses adds 1 word to its sentence and is a sentence of its own (STE Rule 8.5).
    n_words = len(tokens(PAREN_RE.sub(" PAREN ", s)))
    if n_words > cap:
        hits.append(("LENGTH", f"{n_words} words (max {cap})"))
    for m in PAREN_RE.finditer(s):
        n_inner = len(tokens(m.group(1)))
        if n_inner > cap:
            hits.append(("LENGTH", f"{n_inner} words in parentheses (max {cap})"))
    run, prev, last_end, i = [], None, None, 0
    while i < len(spans):
        start, end, tok = spans[i]
        if last_end is not None and body[last_end:start].strip():
            run = flush(run, hits)  # punctuation between two words ends a cluster
        if not tok:
            last_end, i = end, i + 1
            continue
        phrase = match_phrase(words, body, spans, i)
        if phrase:
            key, k = phrase
            rule, match, nounish = word_status(words, key, prev)
            if rule:
                hits.append((rule, match))
            run = run + [key] if nounish else flush(run, hits)
            prev, last_end, i = key.split()[-1], spans[i + k - 1][1], i + k
            continue
        last_end = end
        low = tok.lower().rstrip(APOS)
        low = re.sub(rf"[{APOS}]s$", "", low)
        if skip_token(tok, i == 0):
            run, prev, i = flush(run, hits), low, i + 1
            continue
        parts = [low] if "-" in low and low in words else [p for p in low.split("-") if p]
        status = [word_status(words, p, prev if j == 0 else None) for j, p in enumerate(parts)]
        for rule, match, _ in status:
            if rule:
                hits.append((rule, match))
        nounish = all(st[2] for st in status) if status else False
        if nounish:
            run.append(tok)
        else:
            run = flush(run, hits)
        prev, i = low, i + 1
    flush(run, hits)
    return hits


def match_phrase(words, body, spans, i):
    """Return (phrase, token count) for the longest list phrase that starts at token i, else None."""
    longest = words.get("\0max", 1)
    for k in range(min(longest, len(spans) - i), 1, -1):
        seg = spans[i:i + k]
        if any(body[seg[j][1]:seg[j + 1][0]].strip() for j in range(k - 1)):
            continue
        key = " ".join(t.lower() for _, _, t in seg)
        if key in words:
            return key, k
    return None


def flush(run, hits):
    if len(run) > MAX_CLUSTER:
        hits.append(("CLUSTER", " ".join(run)))
    return []


def word_status(words, tok, prev):
    """Return (rule or None, match, nounish) for one lowercase word."""
    pos = approved_pos(words, tok)
    w = words.get(tok)
    function = bool(pos & FUNCTION_POS) or "v" in pos or bool(w and w["forms"])
    nounish = not function and "adv" not in pos
    if tok.endswith("ing") and tok not in NOT_VERB_ING and not (w and w["app"]):
        return "ING", tok, False
    if not pos:
        if w and w["not"] and prev in DETERMINERS and all(p.strip() == "v" for p, _ in w["not"]):
            return "UNLISTED", f"{tok} (technical-noun candidate)", nounish
        if w and w["not"]:
            alts = "; ".join(f"{p}: {', '.join(a)}" for p, a in w["not"])
            return "NOTAPPROVED", f"{tok} (use {alts})", nounish
        return "UNLISTED", tok, nounish
    if prev in VERB_CUES and "v" not in pos and "n" in pos and prev != "to":
        return "POS", f"{prev} {tok} ({tok} is approved as {'/'.join(sorted(pos))})", nounish
    if prev == "to" and "v" not in pos and "n" in pos and "prep" not in pos:
        alts = [a for p, a in (w["not"] if w else []) if "v" in p]
        if alts:
            return "POS", f"to {tok} ({tok} is approved as {'/'.join(sorted(pos))}; verb: {', '.join(alts[0])})", nounish
    if prev in DETERMINERS and "v" in pos and not (pos - {"v"}) and w and "v" in w["app"]:
        return "POS", f"{prev} {tok} ({tok} is approved as v)", nounish
    return None, None, nounish


def table_cells(line):
    if re.match(r"^\s*\|?\s*:?-{3,}", line):
        return []
    return [c for c in line.strip().strip("|").split("|") if c.strip()]


def check_text(text, words):
    """Return (flags, locked_flags); each row is (line, rule, match, sentence)."""
    flags, locked = [], []
    for span_id, first_line, lines in segments(text):
        for pstart, para in paragraphs(lines, first_line):
            para = QUOTE_RE.sub(lambda m: "QUOTED" + "\n" * m.group(0).count("\n"), re.sub(r"\*\*|__", "", para))
            rows = []
            if para.lstrip().startswith("|"):
                for k, row in enumerate(para.split("\n")):
                    for cell in table_cells(row):
                        for _, sent in split_sentences(cell):
                            rows += [(pstart + k, r, m, sent) for r, m in check_sentence(sent, words, False)]
            else:
                procedural = bool(re.match(r"^\s*\d+[.)]\s", para))
                sents = split_sentences(para)
                for offset, sent in sents:
                    line = pstart + para.count("\n", 0, offset)
                    rows += [(line, r, m, sent) for r, m in check_sentence(sent, words, procedural)]
                if len(sents) > MAX_PARAGRAPH and not re.match(r"^\s*([-*+]|\d+[.)])\s", para):
                    rows.append((pstart, "PARAGRAPH", f"{len(sents)} sentences (max {MAX_PARAGRAPH})",
                                 sents[0][1]))
            for line, rule, match, sent in rows:
                row = (line, rule, match, re.sub(r"\s+", " ", sent).strip())
                (locked if span_id else flags).append(row + ((span_id,) if span_id else ()))
    return flags, locked


def counts(rows):
    c = {}
    for r in rows:
        c[r[1]] = c.get(r[1], 0) + 1
    return c


def project_line(words):
    n, path = words.get("\0project", (0, None))
    if not path:
        return "Project words: 0 (no --project)"
    return f"Project words: {n} ({path})" if Path(path).exists() else f"Project words: 0 ({path} absent)"


def render(target, flags, locked, words=None):
    c = counts(flags)
    out = [f"# check_ste.py: {target}", "",
           f"FLAG total: {len(flags)}. Locked-span flags: {len(locked)}. {project_line(words or {})}.", "",
           "| Rule | Count |", "|---|---|"]
    out += [f"| {r} | {c.get(r, 0)} |" for r in RULES]
    unlisted = {}
    for r in flags:
        if r[1] == "UNLISTED":
            unlisted.setdefault(r[2], []).append(r[0])
    out += ["", "## Unlisted words (fix, or squawk in step{N}_ste_squawks.md)", "",
            "| Word | Count | First line |", "|---|---|---|"]
    out += [f"| {w} | {len(v)} | {v[0]} |" for w, v in sorted(unlisted.items())]
    out += ["", "## FLAG rows", "", "| Line | Rule | Match | Sentence |", "|---|---|---|---|"]
    out += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3].replace('|', '/')} |" for r in flags]
    out += ["", "## Locked-span flags", "", "| Span | Line | Rule | Match | Sentence |", "|---|---|---|---|---|"]
    out += [f"| {r[4]} | {r[0]} | {r[1]} | {r[2]} | {r[3].replace('|', '/')} |" for r in locked]
    return "\n".join(out) + "\n"


def run_controls():
    expected = json.loads((CONTROLS / "ste_expected.json").read_text(encoding="utf-8"))
    default = load_list(FIXTURE_LIST, CONTROLS / "ste_fixture_project.json")
    rows = []
    for name, exp in expected.items():
        words = load_list(FIXTURE_LIST, CONTROLS / exp["project"]) if "project" in exp else default
        if "missing_list" in exp:
            try:
                load_list(CONTROLS / exp["missing_list"])
                obs, ok = "loaded", False
            except ListError as e:
                obs = "ListError: " + str(e).split(". ")[0]
                ok = str(e).startswith("dictionary missing") and "ste_extract.py --pdf ASD-STE100_ISSUE9.pdf" in str(e)
            rows.append((name, "ListError (exit 2)", obs, "PASS" if ok else "FAIL"))
            continue
        flags, locked = check_text(read_text(CONTROLS / name), words)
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
    ap.add_argument("--wordlist", default=str(DEFAULT_LIST))
    ap.add_argument("--project", help="the project's own ste_project.json, in the project directory (squawked words with concurrence)")
    a = ap.parse_args(argv)
    try:
        if a.controls:
            rows = run_controls()
            lines = ["| Control | Expected | Observed | Result |", "|---|---|---|---|"]
            lines += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |" for r in rows]
            table = "\n".join(lines)
            print(table)
            if a.report:
                Path(a.report).write_text("# check_ste.py controls\n\n" + table + "\n", encoding="utf-8", newline="\n")
            return 0 if all(r[3] == "PASS" for r in rows) else 1
        if not a.file:
            ap.error("give FILE or --controls")
        words = load_list(a.wordlist, a.project)
        flags, locked = check_text(read_text(a.file), words)
        rp = Path(a.report) if a.report else Path("cr_scratch") / f"step{a.step}_engineer_check_ste_{Path(a.file).stem}.md"
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(render(a.file, flags, locked, words), encoding="utf-8", newline="\n")
        print(f"FLAG total {len(flags)}; locked-span flags {len(locked)}; {counts(flags)}. "
              f"{project_line(words)}. Report: {rp}")
        return 0
    except ListError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    except LockError as e:
        print(f"error (malformed marker): {e}", file=sys.stderr)
        return 2
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
