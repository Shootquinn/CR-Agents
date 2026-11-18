"""Locked-span marker parser and stripper.

One parser for every script that reads paper files. A locked span is human
text that no agent or script edits. It sits between marker lines:

    <!-- LOCKED L1 -->
    ...human text, copied from its source file...
    <!-- /LOCKED L1 -->

Markers sit on their own lines. The span is the text between them.

Usage:
    python scripts/lockspans.py FILE [--step N] [--report PATH]
        Parse FILE and report its spans. Exit 0 PASS, 2 on a malformed marker.
    python scripts/lockspans.py --strip IN OUT [--tag-pattern REGEX]
        Write OUT: IN with marker lines and paragraph tags removed. A span that
        sat inside a paragraph rejoins the text before and after it with one
        space; no blank line is left where a marker sat. The default tag
        pattern is the paragraph tag format <!-- Pn.m --> or
        <!-- Pn.m | T-xx | source -->. Exit 0, or 2 on a malformed marker.
    python scripts/lockspans.py --controls [--report PATH]
        Run scripts/controls/lockspans_* against lockspans_expected.json.
        Exit 0 if every control matches, 1 otherwise.

Malformed (exit 2): an open marker with no close; a LOCKED marker inside
another span; a close marker with no open span; a close ID that differs from
the open ID.

Python 3.14; run with PYTHONIOENCODING=utf-8. Input CRLF is read as LF.
"""

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

OPEN_RE = re.compile(r"^\s*<!--\s*LOCKED\s+(\S+?)\s*-->\s*$")
CLOSE_RE = re.compile(r"^\s*<!--\s*/LOCKED\s+(\S+?)\s*-->\s*$")
DEFAULT_TAG_PATTERN = r"<!--\s*P\d+\.\d+(?:\s*\|[^>]*?)?\s*-->"

HERE = Path(__file__).resolve().parent
CONTROLS = HERE / "controls"


class LockError(ValueError):
    """Malformed LOCKED markers."""


@dataclass
class Span:
    id: str
    open_line: int  # 1-based line of the open marker
    close_line: int  # 1-based line of the close marker
    text: str  # lines between the markers, joined with LF


def read_text(path):
    data = Path(path).read_bytes().decode("utf-8")
    return data.replace("\r\n", "\n")


def parse(text):
    """Return the list of Spans in text. Raise LockError on a malformed marker."""
    spans = []
    current = None
    body = []
    for n, line in enumerate(text.split("\n"), start=1):
        m_open = OPEN_RE.match(line)
        m_close = CLOSE_RE.match(line)
        if m_open:
            if current is not None:
                raise LockError(
                    f"line {n}: LOCKED {m_open.group(1)} opens inside span "
                    f"{current[0]} (opened line {current[1]})"
                )
            current = (m_open.group(1), n)
            body = []
        elif m_close:
            if current is None:
                raise LockError(f"line {n}: /LOCKED {m_close.group(1)} has no open span")
            if m_close.group(1) != current[0]:
                raise LockError(
                    f"line {n}: /LOCKED {m_close.group(1)} closes span {current[0]}"
                )
            spans.append(Span(current[0], current[1], n, "\n".join(body)))
            current = None
        elif current is not None:
            body.append(line)
    if current is not None:
        raise LockError(f"line {current[1]}: LOCKED {current[0]} has no close marker")
    return spans


def segments(text):
    """Split text into (span_id or None, first_line, lines) runs.

    Marker lines are dropped. Raises LockError on a malformed marker.
    """
    parse(text)  # validate first
    out = []
    span_id = None
    run = []
    run_start = 1
    for n, line in enumerate(text.split("\n"), start=1):
        m_open = OPEN_RE.match(line)
        m_close = CLOSE_RE.match(line)
        if m_open or m_close:
            if run:
                out.append((span_id, run_start, run))
            span_id = m_open.group(1) if m_open else None
            run = []
            run_start = n + 1
            continue
        if not run:
            run_start = n
        run.append(line)
    if run:
        out.append((span_id, run_start, run))
    return out


def strip(text, tag_pattern=DEFAULT_TAG_PATTERN):
    """Remove marker lines and paragraph tags; rejoin spans to their paragraphs."""
    parse(text)
    tag_re = re.compile(tag_pattern)
    out = []
    pending_join = False  # a marker or tag line was removed after a non-blank line
    for line in text.split("\n"):
        if OPEN_RE.match(line) or CLOSE_RE.match(line) or tag_re.fullmatch(line.strip()):
            if out and out[-1].strip():
                pending_join = True
            continue
        if tag_re.search(line):
            line = tag_re.sub("", line).strip()
        if pending_join and line.strip():
            out[-1] = out[-1].rstrip() + " " + line.lstrip()
        else:
            out.append(line)
        pending_join = False
    return "\n".join(out)


def report_path(step, script, target):
    return Path("cr_scratch") / f"step{step}_engineer_{script}_{Path(target).stem}.md"


def run_controls():
    expected = json.loads((CONTROLS / "lockspans_expected.json").read_text(encoding="utf-8"))
    rows = []
    for name, exp in expected.items():
        text = read_text(CONTROLS / name)
        try:
            out = strip(text, exp.get("tag_pattern", DEFAULT_TAG_PATTERN))
            exit_code = 0
        except LockError:
            out = None
            exit_code = 2
        observed = f"exit {exit_code}"
        ok = exit_code == exp["exit"]
        expect_txt = f"exit {exp['exit']}"
        if "strip_equals" in exp:
            want = (CONTROLS / exp["strip_equals"]).read_bytes()
            equal = out is not None and out.encode("utf-8") == want
            observed += ", strip byte-equal" if equal else ", strip differs"
            expect_txt += ", strip byte-equal"
            ok = ok and equal
        rows.append((name, expect_txt, observed, "PASS" if ok else "FAIL"))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--strip", action="store_true")
    ap.add_argument("--tag-pattern", default=DEFAULT_TAG_PATTERN)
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
                Path(a.report).write_text("# lockspans.py controls\n\n" + table + "\n", encoding="utf-8")
            return 0 if all(r[3] == "PASS" for r in rows) else 1
        if a.strip:
            if len(a.files) != 2:
                ap.error("--strip takes IN OUT")
            Path(a.files[1]).write_bytes(strip(read_text(a.files[0]), a.tag_pattern).encode("utf-8"))
            print(f"wrote {a.files[1]}")
            return 0
        if len(a.files) != 1:
            ap.error("give one FILE")
        target = a.files[0]
        spans = parse(read_text(target))
        lines = [f"# lockspans.py: {target}", "", "Result: PASS", "",
                 "| ID | Open line | Close line | Characters |", "|---|---|---|---|"]
        lines += [f"| {s.id} | {s.open_line} | {s.close_line} | {len(s.text)} |" for s in spans]
        rp = Path(a.report) if a.report else report_path(a.step, "lockspans", target)
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"PASS: {len(spans)} span(s). Report: {rp}")
        return 0
    except LockError as e:
        print(f"FAIL (malformed marker): {e}", file=sys.stderr)
        return 2
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
