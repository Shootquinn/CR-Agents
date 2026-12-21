# Test-Driven Documentation (TDD)
## A Method for Technical Document Drafting

---

## Synopsis

**Claude excels at software engineering, so treat your writing project like an Agile software project which defines acceptance tests first, then builds content that passes the tests.**

---

## The Process (3 Prompts)

Each prompt can be run in a separate chat. Attach the output of each step as input to the next.

### Prompt 1: Generate Test Suite

```
I need to write a [DOCUMENT TYPE] about [TOPIC].

Requirements:
- [Audience]
- [Purpose]
- [Constraints: format, deadline; length shapes the prompt and is never a test]
- [Questions it must answer]
- [Source materials]

Create a comprehensive test suite (around 150 tests; use your 
engineering judgment based on document complexity) which this 
document must pass.

Organize tests by scope:

WHOLE-DOCUMENT TESTS
- Requirements that apply to the complete document
- Examples: "All sections use consistent terminology," "Executive abstract should be concise," "No contradictory claims between sections"
- These are validated once, against the finished draft

SECTION-LEVEL TESTS  
- Requirements specific to each major section
- Examples: "Section 3 states the selection criteria explicitly," 
  "Section 6 includes the calculation showing 78%"
- These are validated while drafting each section

REQUIRED:
- Thesis statement in the test plan. This can be provided by the user or synthesized by you from a preponderance of the requirements. Its factual claims carry in-text citations to their sources. 
- A test for every prose deliverable that a plain-order report exists for its final text and that the last writing persona fixed every FLAG row or wrote a kept-with-reason note. A FLAG is a candidate and does not FAIL the test. The test checks disposition, so a count above zero passes.
- A suite for a reader-facing report carries one STE test group (dictionary words, sentence length, noun clusters), run by `scripts/check_ste.py --project PATH`. Each flagged row is fixed, or squawked when it is a word (`supplements/writing-guides/ste.md`).

For each test, specify:
- What is being tested
- Pass/fail criteria  
- Evidence required (if applicable)

```

### Prompt 2: Generate Outline

```
Create an outline which, if followed, would produce a document that 
passes all of the tests in the attached TDD test suite. Each paragraph 
should start with a topic sentence, which should support the main 
thesis.

In the outline, include each topic sentence for each paragraph as the 
bullet for the paragraph instead of inventing a more concise paragraph 
title or name. It is often easier to just write the full sentence than 
develop a laconic bullet point.

What Is a Topic Sentence?
"A topic sentence introduces the main idea of a paragraph and supports the main thesis of a paper or essay. The topic sentence is typically the first sentence of a paragraph, and it introduces the subject of a paragraph by laying out a controlling idea or particular point of view on the topic. The rest of the paragraph will include supporting sentences with examples and evidence to support the main point." (source: https://www.masterclass.com/articles/topic-sentence-guide)

[Attach: TDD test suite from Prompt 1]
```

### Prompt 3: Write the Document

```
Write the document using the attached outline. Each paragraph starts 
with its topic sentence from the outline. Develop each into a complete 
paragraph that supports the main thesis.

[Attach: Outline from Prompt 2]
[Attach: Any reference materials needed]
```

---

## Key Principles

1. **Tests before content.**

2. **Organize by location, tag by severity.** When drafting Section 3, you need Section 3's tests, and you check to make sure they support the overall thesis.

3. **Topic sentences, not headings.** "Introduction" tells you nothing. A topic sentence tells you exactly what to write. Some paragraphs make a claim ("Nuclear and conventional aircraft carriers achieve identical maximum speeds."); some introduce their subject ("The compressor installed in the lab is a Speedaire two-stage air compressor."). Every paragraph starts with one, and every one supports the thesis.

4. **Trace everything.** Every test maps to content. Every claim maps to evidence. Orphans indicate gaps. Careful traceability can help detect hallucinations or temperature drifts.

5. **Validate at outline stage.** Running the tests is cheap.

6. **Audit tests on architecture migration.** When the system under test changes structure, every existing test that opens or references the old structure must be audited in the same step. We want to avoid missing tests that were broken by the migration and not fixed.

7. **Verify test sources against primary materials.** Any test that cites a source document (work order, SOW, RFP, customer requirement, specification, peer-reviewed paper) must be verified against that source before the test suite is accepted as the contract. Does the source say what the test claims it says? A test that attributes a requirement to a numbered SOW clause must be checked against the SOW to confirm the clause exists and contains the claimed language. A test that attributes a number to a paper must be checked against the paper. This rule exists because LLMs confidently fabricate plausible-sounding source attributions. The verification burden is on the agent writing or modifying the test. However, reviewers of the test suite must also verify any source claims they encounter that they have not personally checked. See 8 for how the deliverable must have facts mapped back to tests as well.

8. **Every claim of fact gets a test linked to a primary source.** Any factual claim in the document (a number, a measurement, a regulatory threshold, a personnel commitment, a cited result) should have a corresponding test in the suite, and that test should name the primary source it will be validated against. The source can be a paper, a regulation, a budget spreadsheet, a letter of commitment, meeting minutes, or a markdown summary of any of these. If the source is on disk or retrievable, the test is verifiable. If the claim has a test and the test maps to an accessible source, verification is straightforward and the claim is low-risk. If the claim has no test and no source, or is simply referencing an abstract or pubmed metadata, it is high-risk. High-risk claims can either be LLM confabulation (plausible-sounding details generated because specificity correlates with factual content in training data) or a human assertion that was inserted without sourcing and never revisited. Both failure modes produce the same result: a specific, plausible, internally consistent claim that no one can trace to reality. Analytical conclusions, design rationale, and argumentative framing are the author's territory. This principle (No. 8) targets empirical claims: numbers, dates, measurements, regulatory classifications, personnel hours, cited results.

9. **Every detector and numeric gate runs a zero control, a known-bad control, and, for tests on prose, a paraphrase control before its output is trusted.** The zero control is a known-clean case that must read zero. The known-bad control is a synthetic case with a planted defect that must fire. Record both results next to the gate's output. The rule covers an AI-tell grep, a fact-check pass and an echo-site audit as much as a geometry probe. A gate that was never shown to fire passes everything. Its green result carries no information. A count with no zero control cannot be told from noise, so a nonzero reading may be the detector's own floor. A test on prose also runs a paraphrase control: the required content, worded differently, must pass. Test for the concept the brief requires, not the brief's words, unless the brief fixes the exact text. When a test fails on text that meets its criterion, the suite owner fixes the test; the writer does not reword prose to satisfy it.

10. **Run the suite red first.** Run every test on the untouched baseline before building anything. A test that passes at baseline is labelled an invariant, and gates that cannot fail are replaced.

---

## On Test Count

"Around 150" is a starting point. Use engineering judgment:

- A short article might need 30 tests
- A complex regulatory submission might need 400+
- Software projects routinely use thousands of tests

The right number is whatever comprehensively covers your deliverable's requirements without inventing tests for their own sake. Avoid creating 5 tests for this document and 10 for this document. The true deliverable of the [day, hour, whatever] is what the test plan should be written to, and it should be dedicated to the support of that single deliverable.

---

## The Revision Pass (Optional Prompt 4)

After the document passes its test suite, a dedicated editing pass can improve prose quality without changing technical content. This addresses a specific LLM failure mode: text that passes all technical tests but reads like statistical average prose (correct but lifeless). Using the analogy to Agile software development, we have the tests green, now we need to go back and add the "elegance." 

The revision pass operates under strict constraints:
- **Cut first.** Add a word only to save the reader a second read (a dropped verb, a pronoun with no antecedent, a figure without its noun). AI puffery rarely helps a sentence.
- **Preserve all technical meaning.** Technical nouns and technical verbs (`supplements/writing-guides/ste.md`) survive. Decorative language and performative candor/epistemics do not.
- **Test suite remains the contract.** Edits cannot introduce new test failures. Run the suite again after revision.

This pass runs after content is frozen, so there is no risk of scope creep. A reviewer familiar with the domain (not just consistency checking, but evaluating whether a cognizant reader can follow the technical design intent) should verify that edits did not break the document's communication architecture.

Prompt 4:
```
Do a review/editing pass on the document. Using an analogy to Agile software development, we have the tests green, now we need to go back and add the "elegance." 

The revision/editing pass should operate under strict constraints:
- **Cut first.** Add a word only to save the reader a second read (a dropped verb, a pronoun with no antecedent, a figure without its noun). AI puffery rarely helps a sentence.
- **Preserve all technical meaning.** Technical nouns and technical verbs (`supplements/writing-guides/ste.md`) survive. Decorative language and performative candor/epistemics do not.
- **Test suite remains the contract.** Edits cannot introduce new test failures. Run the suite again after revision.

This pass runs after content is frozen, so no scope creep. After editing the copy and running the tests, imagine you are a reviewer familiar with the domain (not just consistency checking, but evaluating whether a cognizant reader can follow the technical design intent) and verify that edits did not break the document's communication architecture.
```
