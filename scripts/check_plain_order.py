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
| PASSIVE | is/are/was/were/be/been/being + a word ending in -ed (not seed, need, speed, feed) with no by-phrase agent in the same clause | "The limits are printed in the text." |
| POINTER | amount of, level of, degree of, extent of | "a large amount of drift" |
| RIDDLE | only with, only if, only when | "It counts only with a date stated." |
| NEGATED | Sentence opens with No ... is/are/was/were, or with None of | "No row is a measured row." |
| CLEFT | Sentence opens with What ... is/are/was/were | "What drives the error is the gain." |
| CHAIN | Two or more of with, using, via in one sentence | "built with X, using Y" |
| THIS | Sentence opens with This/These/That/Those + a word absent from the previous sentence | "This effect is known." |
| COLON | 1 or more clauses holding a verb-list word after the first colon | "The plant has one limit: the oven needs 14 kW." |
| SEMI | A semicolon followed by a clause (a verb-list word before the next comma) | "The drill digs the ice; the oven feeds the plant." |
| LEFT | Sentence opens with a preposition, subordinator or -ing/-ed participle and its first comma comes 4 or more words in; or a stacked appositive (opener, comma, a determiner phrase, comma, a determiner subject) | "Of the 47 technologies on the roadmap, 17 are ready now." |
| PERSON | An inanimate study object (gate, G1-G4, table, figure, technology, card, lane, study, report, roadmap, strategy, choice, contribution, scenario, era, section, appendix, chain, link, area) as the subject of an agent verb (wait on/for, decide, want, know, tell, aim, prepare, hold ... back, need to, expect, hope, believe, prefer, refuse, sees); any non-person subject that waits on or for a gate; a table header cell that opens with an agent verb | "Each of the four gates holds a set of technologies back." |

LEFT is the left-branching (Yoda order) tell: a fronted phrase of 4 or more
words before the main subject. Its opener words are In, At, By, Across, Of, On,
Over, Within, Between, After, Before, Among, Through, Beyond, During, From,
Throughout, Without, Once, When, Where, Because, If, As, Since, Unlike,
Despite, and a capitalized -ing or -ed word of 5 or more letters (a short list
of nouns such as Nothing and Hundred excluded). A fronted time or place phrase
of 3 words or fewer ("In 2030, the plant starts.") does not fire. The FRONTED
openers are left to FRONTED, so one opener gives one hit. Bracket tags are
removed first. No hit when the text before the first comma holds a colon or
semicolon, when the word after the comma starts a new clause or phrase (and,
but, so, which, with, from and the like: the comma then closed a main clause
whose subject was the -ing/-ed noun phrase), or, for a non-subordinator opener,
when the text before the comma holds a common finite verb (is, are, has, needs,
sits ...). The rule counts words, not parses: a left branch with no comma does
not fire ("At pilot scale the train draws 14 kW." is missed).

PASSIVE fires only on an agentless passive. The clause tail runs from the end
of the match to the first ; : . , a comma followed by and, but, or, so, yet,
which, while or whereas, the next PASSIVE match, or the end of the sentence.
A "by" in the tail followed by an agent word clears the hit ("caused by an
improper flap setting", "tested by NASA"). A number after "by" (2030, 10) and
these non-agent words name no actor, so the hit stands: hand, weight, mass,
volume, area, default, design, far, then, now, way, contrast, comparison,
means. Known miss: irregular participles without -ed (built, run, held, made)
never fire, agented or not; the rule counts words, not parses.

PERSON (rule R57, no personification) finds the subject of each agent verb by
words: the text before the verb, less parentheses, bracket tags and quoted text,
is cut at the last comma, semicolon, colon, table cell bar or subordinator (an insertion set off
by commas just before the verb is dropped first); a relative "that/which/who"
just before the verb points to the noun before it; "Each of", "One of" and the
like are skipped; the phrase is cut at its first preposition or "that", and its
last word is the head. A phrase holding a finite verb gives no head. A label
(6.4, G1) hands over to the word before it; G1-G4 alone count as a gate. "Need
to be" does not fire. Agent verbs after a determiner ("the wait", "a decided")
are nouns or adjectives and do not fire. A wait on or for a gate fires on any
subject but a person or group (team, participant, crew, agency, CSA ...).
Quoted text is skipped: a quote is the speaker's words. Opens, lists, gives,
shows and sets never fire. Known misses: a pronoun subject ("which it holds
back"), a subject the cut does not reach, and verbs absent from the list.

COLON and SEMI share one verb test: a verb-list word counts only when it is
not directly followed by a comma, semicolon, period or the end of the text and
not directly preceded by a determiner or possessive (a, an, the, its, their,
his, her, our, each, every, this, that, these, those, any, no), so a noun list
("three inputs: power draw, ice grade and water.", "... and its feed line.")
does not fire.
Verbs absent from the list (heats, rotates) are missed.

One departure from the source tell list: the with/using/via threshold is two,
not three. THIS also fires on "Those".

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

RULES = ["FRONTED", "PASSIVE", "POINTER", "RIDDLE", "NEGATED", "CLEFT", "CHAIN", "THIS", "COLON", "SEMI", "LEFT", "PERSON"]

FRONTED_RE = re.compile(r"^(Under|Given|With|For|In the context of|While|Although)\b")
PASSIVE_RE = re.compile(r"\b(is|are|was|were|be|been|being) (?!(?:seed|need|speed|feed)\b)\w+ed\b", re.I)
# PASSIVE clause tail ends at ; : . or a comma before a clause-joining word.
CLAUSE_END_RE = re.compile(r"[;:.]|,\s*(?:and|but|or|so|yet|which|while|whereas)\b", re.I)
BY_RE = re.compile(r"\bby\s+([\w'-]+)", re.I)
BY_NON_AGENT = {"hand", "weight", "mass", "volume", "area", "default", "design", "far", "then",
                "now", "way", "contrast", "comparison", "means"}
POINTER_RE = re.compile(r"\b(amount|level|degree|extent) of\b", re.I)
RIDDLE_RE = re.compile(r"\bonly (with|if|when)\b", re.I)
NEGATED_RE = re.compile(r"^(No\b.*?\b(is|are|was|were)\b|None of\b)")
CLEFT_RE = re.compile(r"^What\b.*?\b(is|are|was|were)\b")
CHAIN_RE = re.compile(r"\b(with|using|via)\b", re.I)
# COLON: a clause start after the first colon, then a verb-list word before the next comma or semicolon.
COLON_VERBS = (r"is|are|was|were|has|have|had|holds?|needs?|sits?|runs?|draws?|carr(?:y|ies)|keeps?|makes?|"
               r"leads?|serves?|covers?|shows?|gives?|puts?|sets?|names?|stands?|stays?|fits?|reaches?|"
               r"returns?|pairs?|merges?|places?|applies|ran|drew|wrote|built|ranked|moved|assessed|"
               r"contributes?|grows?|changes?|asks?|backed|follow|means|matches|enters?|enter|align|spans?|"
               r"rests?|operated|turns?|adds?|drives?|measures?|yields?|splits?|digs?|prepares?|disposes?|"
               r"sizes?|carries|opens?|takes?|counts?|harvests?|links?|joins?|feeds?|scores?|meets?|"
               r"supplies|supply|ties?|lists?|prints?|states?|reports?")
# A verb-list word directly followed by , ; . or the end of the text is a noun ("power draw, ice grade"),
# and so is one directly preceded by a determiner or possessive ("its feed line").
DETERMINERS = ("a", "an", "the", "its", "their", "his", "her", "our", "each", "every",
               "this", "that", "these", "those", "any", "no")
NOT_AFTER_DET = "".join(rf"(?<!\b{w} )(?<!\b{w.capitalize()} )" for w in DETERMINERS)
VERB = rf"{NOT_AFTER_DET}\b(?:{COLON_VERBS})\b(?![,;.]|$)"
COLON_RE = re.compile(rf"(?:^|, |; |, and |, so )[^,;]*?{VERB}")
COLON_MIN = 1
# SEMI: a segment after "; " that holds a verb-list word before its first comma.
SEMI_RE = re.compile(rf"^[^,;]*?{VERB}")
THIS_RE = re.compile(r"^(This|These|That|Those)\s+([A-Za-z][\w-]*)")
# PERSON: an inanimate study object as the subject of an agent verb (R57).
PERSON_NOUNS = {"gate", "gates", "table", "tables", "figure", "figures", "technology", "technologies",
                "card", "cards", "lane", "lanes", "study", "studies", "report", "reports", "roadmap",
                "roadmaps", "strategy", "strategies", "choice", "choices", "contribution",
                "contributions", "scenario", "scenarios", "era", "eras", "section", "sections",
                "appendix", "appendices", "chain", "chains", "link", "links", "area", "areas"}
# "that" stays out of the determiner guard here: "the gate that decides" is a relative clause.
PERSON_NOT_AFTER_DET = "".join(rf"(?<!\b{w} )(?<!\b{w.capitalize()} )" for w in DETERMINERS if w != "that")
PERSON_VERB_RE = re.compile(
    rf"{PERSON_NOT_AFTER_DET}\b(?:(?:waits?|waited) (?:on|for)|decides?|decided|wants?|wanted|knows?|knew|"
    r"tells?|told|aims?|aimed|prepares?|holds?(?: [\w'-]+){0,5}? back|needs? to(?! be\b)|"
    r"expects?|expected|hopes?|believes?|prefers?|refuses?|sees)\b", re.I)
# A wait on a gate personifies any subject but a person or group.
PERSON_WAIT_GATE_RE = re.compile(rf"{PERSON_NOT_AFTER_DET}\b(?:waits?|waited) (?:on|for) (?:the )?(?:gates?\b|G[1-4]\b)",
                                 re.I)
PERSON_ACTORS = {"team", "teams", "participant", "participants", "owner", "owners", "people", "crew",
                 "crews", "we", "they", "i", "he", "she", "you", "engineer", "engineers", "reviewer",
                 "reviewers", "group", "groups", "agency", "agencies", "partner", "partners", "industry",
                 "operator", "operators", "csa", "nasa", "esa", "jaxa", "canada", "who"}
# Table header cell that opens with an agent verb ("| Waits on |").
PERSON_CELL_RE = re.compile(r"(?<=\|)\s*((?:waits?|waited) (?:on|for)|decides|wants|knows|tells)\s*(?=\|)", re.I)
PERSON_CLAUSE_RE = re.compile(r"[;:,|]|\b(?:because|if|when|while|whereas|until|unless|since|whether|"
                              r"where|that|who|whom|(?<!\bof )which)\b", re.I)
PERSON_STOP = {"of", "that", "which", "who", "in", "on", "for", "from", "with", "at", "to", "by",
               "under", "across", "over", "within", "between", "after", "before", "among", "through",
               "during", "about", "into", "per", "and", "or"}
PERSON_QUANT = {"each", "one", "all", "none", "any", "both", "some", "most", "several", "many", "few",
                "two", "three", "four", "five", "every"}
PERSON_FINITE = re.compile(rf"^(?:{COLON_VERBS}|uses?|used|does|did|do|can|will|may|must|should|would|could)$",
                           re.I)
PERSON_LABEL_RE = re.compile(r"^(?:\d[\w.]*|[A-Z]\.\d+[\w.]*|[A-Z]{1,3}-?\d+[\w.]*)$")
LEFT_OPENERS = {"In", "At", "By", "Across", "Of", "On", "Over", "Within", "Between", "After",
                "Before", "Among", "Through", "Beyond", "During", "From", "Throughout", "Without",
                "Once", "When", "Where", "Because", "If", "As", "Since", "Unlike", "Despite"}
LEFT_NOT_PARTICIPLE = {"nothing", "something", "anything", "everything", "thing", "things",
                       "string", "spring", "morning", "evening", "ceiling", "building",
                       "hundred", "indeed", "united", "speed", "breed", "bleed"}
LEFT_PART_RE = re.compile(r"^[A-Z][a-z]{2,}(ing|ed)$")
DETERMINER_RE = re.compile(r"^(the|a|an|its|their|this|these|each|every|our)\b", re.I)
LEFT_MIN = 4
LEFT_SUBORDINATORS = {"Once", "When", "Where", "Because", "If", "As", "Since"}
# A fronted phrase hands over to its subject; a comma followed by one of these
# words closes a main clause instead, so the sentence was in plain order.
LEFT_NOT_SUBJECT = {"and", "but", "or", "nor", "so", "yet", "which", "who", "whose", "whom",
                    "where", "while", "with", "without", "from", "above", "below", "at", "in",
                    "on", "by", "for", "to", "as", "than", "then", "including", "plus"}
LEFT_VERB_RE = re.compile(r"\b(is|are|was|were|has|have|had|needs?|sits?|holds?|runs?|feeds?|"
                          r"keeps?|draws?|makes?|leads?|serves?|covers?|shows?)\b", re.I)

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
    passives = list(PASSIVE_RE.finditer(s))
    for i, m in enumerate(passives):
        end = passives[i + 1].start() if i + 1 < len(passives) else len(s)
        tail = s[m.end():end]
        if cut := CLAUSE_END_RE.search(tail):
            tail = tail[:cut.start()]
        if not any(agent_word(w) for w in BY_RE.findall(tail)):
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
    if ": " in s:
        n = len(COLON_RE.findall(re.sub(r"\*\*|__", "", s).split(": ", 1)[1]))
        if n >= COLON_MIN:
            hits.append(("COLON", f"{n} clauses after colon"))
    if "; " in s and any(SEMI_RE.search(seg) for seg in re.sub(r"\*\*|__", "", s).split("; ")[1:]):
        hits.append(("SEMI", "clause after semicolon"))
    if hit := left_branch(head):
        hits.append(("LEFT", hit))
    for hit in person_hits(s):
        hits.append(("PERSON", hit))
    return hits


def agent_word(word):
    """True when the word after "by" names an actor (not a number or a BY_NON_AGENT word)."""
    return not (word[0].isdigit() or word.lower() in BY_NON_AGENT)


def person_subject(before):
    """Return the head word of the subject that the text before an agent verb ends with, else None."""
    before = before.rstrip()
    if before.endswith(","):
        before = before[:-1].rsplit(",", 1)[0] if "," in before[:-1] else ""
    words = WORD_RE.findall(before)
    if words and words[-1].lower() in ("that", "which", "who"):
        words = words[:-1]
    else:
        parts = PERSON_CLAUSE_RE.split(before)
        words = WORD_RE.findall(parts[-1]) if parts else []
        if len(words) > 2 and words[0].lower() in PERSON_QUANT and words[1].lower() == "of":
            words = words[2:]
        if words and words[0].lower() in PERSON_STOP:
            return None
        for i, w in enumerate(words):
            if w.lower() in PERSON_STOP:
                words = words[:i]
                break
        if any(PERSON_FINITE.match(w) for w in words[1:]):
            return None
    if not words:
        return None
    head = words[-1]
    if PERSON_LABEL_RE.match(head):
        if re.match(r"^G[1-4]$", head):
            return "gate"
        head = words[-2] if len(words) > 1 else head
    return head.lower()


def person_hits(s):
    """Return PERSON matches: an agent verb whose subject is an inanimate study object (R57)."""
    s = re.sub(r"\([^()]*\)|\[[^\[\]]*\]", "", s)
    s = re.sub(r"\"[^\"]*\"|“[^”]*”", "\"\"", s)
    s = re.sub(r"\s+", " ", re.sub(r"\*\*|__", "", s))
    hits = [f"| {m.group(1)} |" for m in PERSON_CELL_RE.finditer(s)]
    for m in PERSON_VERB_RE.finditer(s):
        head = person_subject(s[:m.start()])
        wait_gate = PERSON_WAIT_GATE_RE.match(s, m.start())
        if head in PERSON_NOUNS or (wait_gate and head not in PERSON_ACTORS):
            hits.append(f"{head} ... {m.group(0)}")
    return hits


def left_branch(head):
    """Return the fronted phrase when head opens with a left branch, else None."""
    words = head.split()
    if not words:
        return None
    first = words[0].rstrip(",")
    participle = LEFT_PART_RE.match(first) and first.lower() not in LEFT_NOT_PARTICIPLE
    if first not in LEFT_OPENERS and not participle:
        return None
    head = re.sub(r"\[[^\[\]]*\]", "", head)
    parts = head.split(",")
    if len(parts) < 2 or re.search(r"[:;]", parts[0]):
        return None
    after = parts[1].split()
    if after and after[0].lower() in LEFT_NOT_SUBJECT:
        return None
    if first not in LEFT_SUBORDINATORS and LEFT_VERB_RE.search(parts[0]):
        return None
    if len(parts[0].split()) >= LEFT_MIN:
        return parts[0].strip()
    if len(parts) >= 3 and DETERMINER_RE.match(parts[1].strip()) and DETERMINER_RE.match(parts[2].strip()):
        return (parts[0] + "," + parts[1]).strip() + " (stacked)"
    return None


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
