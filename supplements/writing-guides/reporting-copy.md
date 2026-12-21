# Reporting copy

How to order a technical finding so it survives being read. Derived from Joshua Schimel, *Writing Science: How to Write Papers That Get Cited and Proposals That Get Funded* (Oxford University Press, 2012).

## Scope

Applies to engineering reporting copy — test results, build reports, analysis writeups, and the first draft of any section carrying technical claims.

This governs **order, not voice**. Terse, declarative and in STE words, with occasional domain words (`ste.md`), is correct and stays correct. Nothing here asks for warmth, sentence variety, contractions, or a wider audience. That is the composition pass, it happens later, and someone else does it. Every rule below makes the copy shorter and more specific.

## Lead with what was learned

State the finding, then the procedure that produced it. Compressed, the form is "to learn X, we did Y." Dropping the "to learn X" is the standard failure.

## Data First

Present the measurement, then the inference. A claim placed ahead of its evidence reads as a plot imposed on the data.

## Just the Facts, Ma'am

An engineer up past midnight does not write extra shit. Initial reporting copy should be straight and do the point, like Joe Friday from Dragnet: "Just the facts, ma'am."

Write it the way you would tell another engineer at the end of a long shift: name the thing first, then say what it does or what causes it. "Tail strikes on takeoff are caused by an improper flap setting, improper takeoff thrust or early rotation." Never reorder a sentence to clear a checker flag. If the plain sentence trips one, say so in the check report and keep it.

## Data, Inference, and Interpretation

At any point a reader should be able to tell which material is data, which is inference, and which is interpretation.

## Build each paragraph

Every paragraph starts with its topic sentence from the outline, and every paragraph supports the thesis (method/tdd_method.md Prompt 2). Some topic sentences state a result; some introduce the subject. A paragraph that reports a result is built in three moves: topic sentence, problem, tentative solution.

Topic sentence. Write it as the outline gives it. A reader who stops here knows what the paragraph is about.

Problem. Name what stands in the way of the claim: the failure, the gap, the unmet requirement, the reading nothing yet explains. Give its size.

Tentative solution. State the candidate answer, or the candidates ranked by the evidence behind each. Mark each as tentative until a measurement closes it, and name that measurement. End the paragraph here.

A paragraph with two problems or topic sentences is two paragraphs.

One claim per sentence. A topic sentence carries no colon or semicolon, except the semicolon between citations in an APA parenthetical. Elsewhere a colon introduces only a list of nouns, and no semicolon joins clauses.

## Avoid Improper Verb Usage

**Don't use Fuzzy verbs** report that something happened without saying what: *evaluated*, *facilitated*, *mediated*, *is controlled by*. They cost the reader the mechanism. In a hypothesis they are fatal (a fuzzy hypothesis cannot be falsified, so it is not worth testing).

**Don't use Nominalizations** turn the action into a noun and leave a weak verb carrying the sentence: *conducted an investigation* for *investigated*. They add length and no information. Keep one only where the name genuinely is the concept.

**Do use active voice.** Subject, verb, object. It names who acts. Use the passive when its subject is the paragraph's topic and a by-phrase names the actor, or when the actor is unknown or does not matter, as in a procedure step ("Samples were held at 37 °C for 24 h"). Otherwise name the actor.
