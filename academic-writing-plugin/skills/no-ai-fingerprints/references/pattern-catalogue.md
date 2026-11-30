# Pattern catalogue

Detailed reference for the no-ai-fingerprints skill. Sections match SKILL.md (A–H).

## Contents
1. Replacement table (vocabulary)
2. Technical-term exceptions
3. Stock phrases and what to do instead
4. Structural patterns with examples
5. Academic examples
6. Technical examples
7. Audit output format

---

## 1. Replacement table

The best replacement is often to cut the word and say the specific thing.

| Avoid | Try instead |
|---|---|
| delve into | examine, look at, analyse, or just state the finding |
| underscore / highlight the importance of | show, indicate, or state the consequence |
| leverage / harness | use, draw on, apply |
| foster | encourage, build, support, develop |
| navigate (figurative) | deal with, handle, work through, or name the actual action |
| illuminate | explain, clarify, show |
| showcase | show, present, demonstrate |
| facilitate | help, allow, make possible, or name the mechanism |
| bolster / elevate | strengthen, raise, improve |
| pivotal / crucial / vital / paramount | central, main, necessary, or cut and show why it matters |
| robust (non-technical) | strong, reliable, well-tested, or the actual property |
| intricate / multifaceted / nuanced | name the parts or the complication |
| transformative / revolutionary / groundbreaking | describe the specific change and its size |
| comprehensive / holistic | complete, whole, wide, or list the scope |
| dynamic | changing, variable, or cut |
| profound | large, deep, or quantify |
| meticulous | careful, detailed, or describe the procedure |
| seamless | smooth, without interruption, or state the measured behaviour |
| landscape / realm | field, area, sector, situation, or name it |
| tapestry | mix, range, or name the elements |
| paradigm (non-technical) | model, approach, framework |
| interplay | relationship, interaction, or describe the direction of effect |
| testament to | shows, is evidence of |
| cornerstone | basis, foundation, main part |
| moreover / furthermore / additionally | often nothing; or "also", "and", or a sentence that makes the link explicit |
| consequently | so, as a result, or restructure |
| notably / importantly | cut; let the content carry the weight |

## 2. Technical-term exceptions

Keep these where they are the field's standard term:

- robust: robust standard errors, robust regression, robustness check
- paradigm: Kuhnian paradigm, experimental paradigm (psychology), programming paradigm
- landscape: landscape ecology, fitness landscape, loss landscape (ML)
- dynamic: dynamic programming, dynamic typing, dynamic range, dynamic assessment
- comprehensive: comprehensive school (UK), comprehensive exam
- facilitate: facilitator role in a named method
- navigate: literal navigation (UI menus, maps)

If unsure, keep the term once and avoid it as decoration elsewhere.

## 3. Stock phrases

| Phrase | Problem | Do instead |
|---|---|---|
| In today's rapidly evolving world/landscape | Generic, could open any essay | Start with the specific issue, data or claim |
| In recent years | Vague time frame | Give the period or event ("Since 2022…") |
| It is important/worth noting that | Empty emphasis | Delete the frame and state the point |
| This underscores the importance of | Emphasis instead of explanation | State the consequence |
| plays a pivotal/crucial role in | Formulaic importance claim | Say what it does and how |
| a multifaceted approach | Abstract | List the components |
| navigating the complexities of | Metaphorical padding | Name the difficulty |
| by leveraging cutting-edge technologies | Technical-sounding, vague | Name the technology and what it does |
| has revolutionised | Overstated | Describe the change and its scale, with evidence |
| further research is needed | Weak unless specific | Name the question, population or method that is missing |
| In conclusion, it is evident that | Formulaic | State the conclusion |
| not only… but also / not merely X; it is Y | Repetitive symmetry | Make the two points directly |
| While X has benefits, it also presents challenges | False balance, no position | Say which outweighs which, and why |
| Overall, / Ultimately, (as openers) | Signals a restating summary | End on the last substantive point |

## 4. Structural patterns

**Triplets.** "efficient, effective, and sustainable" → keep only the qualities that apply and that you can support: "cheaper to run, though not yet faster".

**Trailing -ing clauses.** "Teachers adopted the tool, highlighting the importance of digital literacy." → "Teachers adopted the tool. Most had no training in it, which limited how they used it."

**Template paragraphs.** If every paragraph has the same shape (topic sentence, two supports, summary), merge, split or reorder so each one does a single job: present evidence, draw a distinction, answer an objection, or state a limitation.

**Generic endings.** Delete the final sentence of a paragraph if it only says the point matters. Check whether the paragraph still ends on substance.

**Em dashes.** "The results—which were surprising—showed…" → "The results, which were surprising, showed…" or "The results surprised us. They showed…"

## 5. Academic examples

Vague: "Artificial intelligence plays a pivotal role in revolutionising the educational landscape by fostering innovative, dynamic, and transformative learning experiences."

Specific: "AI feedback tools can point out grammatical errors and suggest changes to sentence structure. How much they help depends on the tool, the writing task and the learner's proficiency."

Unsupported: "Numerous studies have demonstrated the profound impact of artificial intelligence on academic performance."

Marked honestly: "Several studies report gains in [outcome measured] when students use AI writing tools [citation needed: studies reporting effects of AI tools on academic performance, with contexts and effect sizes]." Then tell the user the claim needs sources before submission, and what kind.

Questions to put to any claim: Which studies? Measured how? How large is the effect? In what context?

## 6. Technical examples

Vague: "The system ensures optimal performance and seamless scalability. The data was preprocessed using advanced techniques."

Revised with markers: "On the test set the classifier reaches [accuracy / macro-F1] ([n] headlines, [split]). Preprocessing consisted of [steps, e.g. Unicode normalisation, tokeniser name and version, stop-word handling]. [Scalability: state measured throughput or remove the claim.]"

Then list what the user needs to supply. Don't fill in numbers, tools or versions yourself.

## 7. Audit output format

Use a compact list or table:

| # | Quote | Pattern | Suggested fix |
|---|---|---|---|
| 1 | "Certainly! Here is…" | Chatbot leftover (G) | Delete |
| 2 | "Moreover," (para 2) | Paragraph-opening transition (A) | Delete or state the link |

Afterwards, add two or three sentences: which findings are stronger signals (unverifiable references, chatbot leftovers, a mismatch with the writer's earlier work) and which are weak stylistic ones. Say that the list is a basis for a conversation with the writer, not evidence of AI use.
