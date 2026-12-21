# Collaborative Reasoning + Test-Driven Documentation
By: Quinn Morley, Unleashed Robotics

A method for performing technical work using AI-simulated expert teams, test-driven quality assurance, and (optionally) programmatic CAD. Runs on Claude Code. Applicable to engineering documents, proposals, hardware design, systems analysis, and other complex work where an error is expensive.

Based on Nelson (2026), "Activating Expertise: Human-AI Teams for Collaborative Reasoning," implemented via spawned sub-agents with clean context windows per persona, with accumulated judgement calls to enable a persistent "pseudo-ego." Nelson's method is extended with the Test Driven Documentation method the author developed in late 2025.

---

## Quickstart

Point Claude Code at CLAUDE.md. The entry point for every session is:

```
Read CLAUDE.md. Work through prompt0. Here is my work order: [paste work order or point to file]
```

Or more simply:

```
Read CLAUDE.md. Work through prompt0. Today we're going to design an airplane.
```

CLAUDE.md bootstraps the session: it tells the orchestrator where to find the operational guide, the gameplan, and the accumulator. prompt0 verifies tools and establishes session capabilities. The team assembles, builds a gameplan for your review, writes a test suite, and begins executing. You approve each step before the next one starts.

After compaction or a new session, the recovery incantation is the same: "Read CLAUDE.md, work through prompt0, and read the gameplan."

LLM-PLM (Product Lifecycle Management performed by the LLM) activates when CAD/geometry creation is expected to occur. If CAD work happens later, the team will pick up the supplement automatically. More detail is in the `supplements/llm_plm_cad.md` file.

---

## Why prompt0 Exists

Claude Code arrives relatively unskilled compared to browser Claude. It cannot open PDFs without help, does not know your formatting rules, and has no document production skills out of the box. It relies on web-fetches for capabilities that browser Claude has built in. prompt0 bridges this gap by verifying tool availability (Python, Node.js, Pandoc, LibreOffice), loading the document production toolkit, and confirming the method documents are present. Without it, you spend the first 15 minutes of every session watching Claude Code fumble with basic file operations.

---

## The Team

Twelve personas anchored to biographical reference material form the standing roster. Each runs as a spawned sub-agent with its own clean context window, receiving only the material relevant to their review task. The biographical anchors are the mechanism: a persona grounded in a specific practitioner's published work and documented approach activates that practitioner's domain knowledge.

| Persona | Role | Wave |
|---------|------|------|
| The Manager | Scope discipline and deliverable accountability. Manages by enabling, not directing. The people closest to the work understand it best. | Bookends |
| The Loftsman | Mathematician. Analytical lofting, conic geometry, surface definition. | 1 (technical) |
| The Software Engineer | Software engineer. Test-driven workflow, test suite design, practical methodology. | 1 (technical) |
| The Engineer | Engineer. Code implementation, hardware interfaces, empirical verification. | 1 (technical) |
| The Topologist | Topologist. B-rep topology, Euler operators, topological consistency verification. | 1 (technical) |
| The Motor Designer | Motor designer. Electromagnetic design, magnetic circuits, winding, loss analysis. | 1 (technical) |
| The Space Resources Engineer | Space resources engineer. ISRU domain accuracy, TRL assessment, evidence gates. | 1 (technical) |
| The Writer | Writer. Manuscript composition: arc, order, and prose. | Writing wave (1st pass) |
| The Editor | Editor. AI-ism detection and removal, sentence revision, prose tightening. | Writing wave (2nd pass); Wave 1 in audit mode |
| The Designer | Designer. Document design, echo-site tracking, compliance maps. Reviews every change. | 2 (review) |
| The Systems Engineer | Systems engineer. Conceptual integrity, architecture coherence, revision integrity. | 2 (review) |
| The Fact-Checker | Fact-checker. Source-claim verification, fabrication detection. | 2 (review) |

Wave 1 agents run in parallel on technical work. The writing wave follows integration. Wave 2 agents run sequentially after it. The Manager bookends the cycle.

Nine productive tensions are structural: The Software Engineer vs. The Systems Engineer, The Loftsman vs. The Engineer, The Loftsman vs. The Topologist, The Motor Designer vs. The Engineer, The Engineer vs. The Writer, The Writer vs. The Editor, The Editor vs. The Designer, The Fact-Checker vs. The Designer, The Fact-Checker vs. The Software Engineer.

**The Recruiter.** Spawned when a task requires expertise outside the standing roster. The Recruiter identifies a historical figure whose published work covers the capability gap and produces a persona specification for human approval.

---

## Workflow

```
Work Order / Change Order / Ask
        |
        v
   CLAUDE.md ---------> Bootstraps session, pointers to all files
        |
        v
   prompt0.md --------> Environment setup, tool checks, method docs
        |
        v
   Gameplan -----------> Created BEFORE execution; user reviews
        |
        v
   Test Suite ---------> Pass/fail criteria; The Software Engineer reviews before production
        |
        v
   Execution ----------> Wave 1 technical, integration, Wave 2 review
        |
        v
   Inter-Step Gate ----> The Manager closes; user approves before next step
        |
        v
   Delivery
```

Every step produces reviewable documents on disk. The accumulator preserves persona history across spawns and sessions. If the context window compacts mid-session, CLAUDE.md provides the recovery sequence.

---

## Files Included

| File | Purpose |
|------|---------|
| `CLAUDE.md` | Bootstrap. Read first. File pointers, process rules, recovery protocol. |
| `prompt0.md` | Environment setup. Windows/encoding rules, tool checks, document toolkit. |
| `method/operational_guide.md` | How to run the method. Standing roster, spawn templates, working loop, wave rules. |
| `docs/technical_note.md` | Method architecture and rationale. For human readers who want to understand why. Not read by the orchestrator. |
| `method/tdd_method.md` | Test-driven documentation. Defines how test suites are built and used. |
| `supplements/llm_plm_cad.md` | CAD/geometry supplement. Active only during parametric modeling work. |
| `supplements/signs_of_ai_writing.md` | AI writing detection. 11 categories. Loaded into every Editor spawn. |
| `supplements/source_summaries/md-summary-chat-prompt.md` | Source-summary prompt for lit_review projects. One neutral summary per article, report, or paper. Loaded into every summary spawn. |
| `supplements/source_summaries/md-book-summary-chat-prompt.md` | Book-length variant: chapter agents, visual agents, merge. Loaded into book-summary spawns. |
| `supplements/freecad_api_reference.md` | FreeCAD headless scripting. Project-specific; swap in your own for other CAD tools. |
| `supplements/writing-guides/style.md` | Prose style and register. Loaded into every Writer spawn. |
| `supplements/writing-guides/style-reference.md` | Punctuation, quoting, abbreviations, usage glossary. Lookup only, loaded on demand. |
| `supplements/writing-guides/structure.md` | Document architecture — arc, openings, resolutions, information order. |
| `supplements/writing-guides/reporting-copy.md` | Ordering rules for engineering reporting copy. Loaded into Engineer spawns that produce prose. |
| `supplements/writing-guides/ste.md` | Simplified Technical English rules, paraphrased from ASD-STE100. Loaded into Engineer, Writer and Editor spawns. |
| `supplements/ste/ste_dictionary.json` | ASD-STE100 Issue 9 dictionary words, generated locally by `scripts/ste_extract.py`, not in the repo. Project words live in the project's own `ste_project.json`, in the project directory. |
| `templates/gameplan.md` | Blank gameplan. Objectives, steps, progress log, design notes. |
| `templates/accumulator.md` | Blank accumulator. Per-persona contribution history. |
| `templates/work_order_drafter.md` | Prompt for drafting work orders in web chat before handing to Claude Code. |
| `claude-docx-bundle/` | Document production toolkit. docx and pdf creation and validation. |
| `claude-docx-bundle/docx_style.md` | Formatting rules. Default: Times New Roman 12pt, Unleashed heading hierarchy. |

Simplified Technical English: ASD-STE100 is a trademark of ASD (an EU registered trademark), and the specification is ASD copyright. The dictionary dataset is left out of this repo to respect ASD's CC BY-NC-ND 4.0 licence. Download the official PDF from https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf to the repo root, then generate the dictionary with `python scripts/ste_extract.py --pdf ASD-STE100_ISSUE9.pdf --out supplements/ste/ste_dictionary.json`. The extractor follows a pattern from [AminBlg/SimpleEnglish](https://github.com/AminBlg/SimpleEnglish) `tools/ste-dictionary` (MIT).

---

## Customizing the Document Style

The default formatting style is defined in `claude-docx-bundle/docx_style.md` (Times New Roman 12pt, specific heading hierarchy, APA 7 citations). To use your own style:

1. Place a .docx file in the project root with "STYLE" in the filename (e.g., "USE THIS STYLE.docx").
2. The toolkit detects it automatically and uses it as the formatting reference.
3. If no user style file is found, the default applies.

You can also edit `claude-docx-bundle/docx_style.md` directly to change the defaults.

---

## What You Need to Know

Gameplans are created before execution and may take a couple of iterations to get right.

After The Manager closes a step, Claude Code stops and reports. It does not open the next step until you say so. Use this time to provide feedback, adjust the gameplan, or flag issues.

Work orders can be drafted in Claude web chat using `templates/work_order_drafter.md` before handing them to Claude Code to start a project.
