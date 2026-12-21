# Simplified Technical English

Derived from ASD-STE100, *Simplified Technical English*, Issue 9 (ASD, 2025). The rules below are not the ASD text. Each rule gives its STE rule number. The STE dictionary is in `supplements/ste/ste_dictionary.json`, which holds only the ASD-STE100 words. The repository does not contain the dictionary. To make it, put the ASD-STE100 Issue 9 PDF in the repository root and start `python scripts/ste_extract.py --pdf ASD-STE100_ISSUE9.pdf --out supplements/ste/ste_dictionary.json`. `scripts/check_ste.py` examines text with this dictionary.

## Scope

Use these rules for reporting copy and for each reader-facing report. The Engineer writes the copy in STE. The Writer and the Editor keep the text in STE when they change it.

## Words

**Use approved words, technical nouns and technical verbs (STE Rule 1.1).** The dictionary shows each approved word in capital letters. It also shows words that are not approved, with the approved words that you use in their position. Replace a word that is not approved with one of its alternatives in the JSON.

**Use an approved word only as its approved part of speech and with its approved definition (STE Rules 1.2 and 1.3).** The JSON gives them.

**The dictionary shows the permitted forms of each verb and adjective (STE Rule 1.4).** A form that it does not show is not approved.

**You can use technical nouns and technical verbs (STE Rules 1.5 and 1.12).** A technical noun is the name of an item in the subject of the report. Examples are the name of a part, a material or a unit.

Use the name that the industry uses (STE Rule 1.8). Use a short name (STE Rule 1.9). Use 1 name for 1 item (STE Rule 1.11). Do not use a technical noun as a verb (STE Rule 1.7). Do not use a jargon word or a slang word as a technical noun (STE Rule 1.10).

**Use the same word for the same item each time (STE Rule 9.4).** When the word changes, the reader thinks that the item changes.

## Noun clusters

**Write no more than 3 nouns in a row (STE Rule 2.1).** A group of 4 or more nouns is not easy to read. Divide the group with a preposition, or write it as a clause. Write a technical noun of more than 3 words in full 1 time. Then use a short name (STE Rule 2.2).

## Verbs

**Use only the simple tenses (STE Rules 3.1 and 3.2).** Use the infinitive, the imperative and the simple present tense. Also use the simple past tense and the simple future tense. Use the past participle only as an adjective (STE Rule 3.3). Do not make a tense with "have" and a past participle (STE Rule 3.4).

**Do not use a verb that ends in `-ing` (STE Rule 3.5).** You can use a word that ends in `-ing` only in a technical noun, for example in a part name.

**Make the person or item that does the work the subject of the sentence (STE Rule 3.6).** In descriptive text, use the passive voice only when you do not know who did the work.

**Show the work with a verb (STE Rule 3.7).** Write "the team examined the data". Do not write "the team did an examination of the data".

**Do not use contractions (STE Rule 4.2).** Write "do not", "is not" and "it is".

## Sentences

**Limit the length of each sentence (STE Rules 4.1, 5.1 and 6.3).** In descriptive text, a sentence has a maximum of 25 words. In a procedure, a sentence has a maximum of 20 words. A number, a unit, a quotation and a hyphenated word each count as 1 word (STE Rules 8.6 and 8.7).

**Keep the subject, the verb and the articles of each sentence (STE Rule 4.2).** Put "the", "a" or "this" before a noun when it helps the reader (STE Rule 4.5).

**Connect each sentence to the sentence before it (STE Rule 4.4).** Use the approved connectives in the dictionary, for example "but", "thus" and "then".

**Give 1 instruction in each sentence of a procedure, in the imperative (STE Rules 5.2 and 5.3).** Put a condition before its instruction, with a comma after the condition (STE Rule 5.4).

**Write the sentence again when no approved word can replace a word (STE Rule 9.1).** Do not use phrasal verbs (STE Rule 9.3).

## Paragraphs

**Give each paragraph 1 topic (STE Rule 6.5).** The first sentence gives the topic.

**Write a maximum of 6 sentences in each paragraph (STE Rule 6.6).** Divide a longer paragraph where the next topic starts.

## Punctuation

**Do not use the semicolon (STE Rule 8.1).** Write 2 sentences, or use a vertical list (STE Rule 4.3). A semicolon between citations in APA parentheses is part of the citation.

**Use a hyphen to connect words that have the function of 1 word (STE Rule 8.2).**

**Text in parentheses adds 1 word to the length of its sentence (STE Rule 8.5).** That text is also a different sentence.

## Descriptive writing

**Put known data before new data (STE Rule 6.1).** Give each sentence 1 subject.

**Use the same important words again to connect the text (STE Rule 6.2).** Use the name of an item in each sentence about that item.

**A report uses no imperative.**

## Squawks

A word that is not in the dictionary goes into the text only after a squawk. The Engineer, the Writer or the Editor writes the squawk as a row in `step{N}_ste_squawks.md`. The row gives the word, its part of speech, the rule hit, the first line and the cause. It also gives the approved alternative that does not work. Before revision, the Manager agrees or gives an approved alternative in the row. The Manager then adds each agreed word to the project's own `ste_project.json`, in the project directory (the same schema, source `project`).

Each project squawks the names of its parts and its other technical nouns 1 time. The project squawks them as a group from the term list of the outline. `check_ste.py` shows each word that the dictionary does not have (UNLISTED). It also shows each word that is not approved (NOTAPPROVED). Correct or squawk each word. `check_ste.py --project PATH` reads the words in `ste_project.json` as approved words.

## STE and the other guides

STE controls the words, the sentence length, the verb forms and the punctuation. The register and the rhythm of the text are in `style.md`. `structure.md` controls the arc and the sequence of the information. Usually these guides agree. Use STE where they do not agree. Thus, do not use a contraction, a semicolon or a figurative word picture, but use sentences of different lengths, with a maximum of 25 words.

## Examples

Each row gives the plain version from the trick-sentence list in `CLAUDE.md` and writes it in STE.

| Plain version (`CLAUDE.md`) | STE version |
|---|---|
| "Vehicle reported that the charge limit was reduced, but service mode listed the specific battery failure that generally requires a full replacement." | The vehicle showed that it decreased the charge limit. But the service mode showed the battery fault. Usually, it is necessary to replace the full battery when this fault occurs. |
| "High-voltage battery faults are serious. Service mode provides direct access to the true nature of the HV-battery system faults." | A fault in the high-voltage battery is dangerous. The service mode shows directly the type of each fault in the high-voltage battery system. |
| "Owner alerts are customer-facing and appear to be designed to not cause alarm." | The owner alerts are for the customer. Possibly, the words of the alerts were selected to prevent alarm. |
| "Self-contradiction on the charging screen indicates a breakdown of customer-facing messaging." | The charge screen shows data that does not agree. Thus, the messages to the customer are not correct. |
| "Vehicle self-diagnostics revealed a solid, data-driven understanding of the true nature of the problem, which was not part of customer-facing reporting." | The diagnostic system of the vehicle found the cause of the problem from its data. The messages to the customer did not give this cause. |
| "Poor driver-facing communication obfuscated solid engineering fundamentals for this HV-battery failure." | For this battery fault, the bad messages to the driver did not show the correct engineering. |
| "Customers prefer direct, data-driven fault messages." | Customers want fault messages that give the data directly. |
| "Inconsistent technician and customer-service feedback contributed to the negative experience in this case." | The technician and the customer service gave different answers. The different answers were one cause of the bad experience for the customer. |
