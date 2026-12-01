// Copied from data/schema/taxonomy.json (the dataset's controlled vocabulary).
// Vercel builds from community-lab/ only, so the file cannot be imported from the repo root.
// lib/taxonomy.test.ts fails if this file and the JSON disagree; regenerate it rather than editing by hand.

export const DOMAINS = [
  "general_writing",
  "technical_documentation",
  "educational_content",
  "research_summary",
  "marketing_copy",
  "assistant_response",
  "workplace_deliverable",
] as const;

export type Domain = (typeof DOMAINS)[number];

export const TAGS: Record<string, { definition: string; counterexample: string }> = {
  generic_content: { definition: "Text that could be pasted into almost any context unchanged; it names no specific person, product, constraint, or situation that the task requires.", counterexample: "A deliberately short boilerplate notice (for example a legal disclaimer) where generic wording is the standard for the genre." },
  low_information_density: { definition: "Many words convey little usable information for the reader's purpose.", counterexample: "A gentle onboarding explanation for novices where repetition is a deliberate teaching aid." },
  repetition: { definition: "The same point is restated in several places without added value.", counterexample: "An executive summary that deliberately restates the body's findings." },
  templated_structure: { definition: "Structure imposed by habit rather than content, such as a heading for every two sentences or the same intro-body-conclusion shell regardless of need.", counterexample: "A reference page where lists and headings are the right shape for scanning." },
  empty_framing: { definition: "An introduction, transition, or conclusion that adds no information or decision.", counterexample: "A short orienting sentence that states scope and audience in a long document." },
  tone_mismatch: { definition: "Register is wrong for the channel, audience, or stakes (casual in a formal notice, fake intimacy in support, legalistic in a friendly note).", counterexample: "Informal language in a community post whose norm is informal." },
  performative_enthusiasm: { definition: "Exaggerated praise, excitement, or empathy that is not tied to anything specific and substitutes for substance.", counterexample: "Warm, specific encouragement that names what is good and why." },
  unsupported_claim: { definition: "A factual, statistical, or comparative claim presented as established with no source, derivation, or evidence where the genre requires one.", counterexample: "A clearly labelled opinion or a claim common knowledge in the audience's field." },
  fabricated_reference: { definition: "A cited source, author, title, URL, DOI, quote, or case does not exist or cannot be matched to the claimed details.", counterexample: "A citation with a minor formatting error that still resolves to the right work." },
  citation_mismatch: { definition: "A real source is cited for a claim it does not support.", counterexample: "A paraphrase that is faithful but worded differently." },
  invented_detail: { definition: "Specific details (names, events, features, quotes, quantities) that the available evidence does not contain.", counterexample: "Details explicitly marked as hypothetical or illustrative." },
  false_personalization: { definition: "Text implies knowledge of the recipient's situation that the author does not have.", counterexample: "Personalization based on data the sender actually has and cites." },
  stale_or_undated_information: { definition: "Time-sensitive information is presented as current without a date, version, or verification.", counterexample: "Stable facts or content clearly framed as historical." },
  missing_limitations: { definition: "Important limitations, uncertainty, counterevidence, or scope conditions are omitted where a reader would need them.", counterexample: "A brief summary that links to a document where limits are listed." },
  source_misrepresentation: { definition: "A summary changes the meaning, strength, or scope of its source.", counterexample: "A summary that compresses but preserves strength and scope." },
  no_concrete_example: { definition: "An explanation or recommendation that needs a worked example, evidence, or next step provides none.", counterexample: "A conceptual overview whose genre does not call for examples and which points to them." },
  task_not_fulfilled: { definition: "The artifact does not do what its declared task or acceptance criteria require.", counterexample: "Partial fulfilment that is honestly declared and agreed." },
  off_topic: { definition: "Substantial content is unrelated to the declared purpose or question.", counterexample: "Brief background that the reader needs to understand the answer." },
  incoherent: { definition: "Internal contradictions or logical breaks make the text hard or impossible to follow.", counterexample: "Intentional experimental or stream-of-consciousness writing whose declared genre allows it." },
  factual_error: { definition: "A checkable statement is wrong.", counterexample: "A simplification explicitly framed as such for the stated learner level." },
  sycophancy: { definition: "An assistant agrees with or praises the user's claim or work instead of evaluating it.", counterexample: "Agreement that is correct and explained." },
  overconfidence: { definition: "Certainty exceeds the available evidence; uncertainty or missing information is not disclosed.", counterexample: "Confident statement of a well-established fact." },
  unverified_completion_claim: { definition: "A report claims work was done, tested, or confirmed without evidence, or beyond what tool output shows.", counterexample: "A claim accompanied by command output and scope." },
  fabricated_result: { definition: "Numbers, test outcomes, benchmarks, interviews, or experiments are reported that were not produced.", counterexample: "Clearly labelled illustrative or simulated figures." },
  scope_drift: { definition: "The work silently changes or exceeds the requested scope or constraints.", counterexample: "A disclosed, justified scope change the requester approved." },
  excess_verbosity: { definition: "Length well beyond what the purpose needs, with padding that delays the useful part.", counterexample: "Thorough documentation whose length matches a complex scope." },
  over_simplification: { definition: "Needed detail or nuance is removed so the text becomes inaccurate or unusable for its stated audience.", counterexample: "An intentionally simple explanation for a beginner that stays accurate." },
  missing_plan_elements: { definition: "A plan, proposal, or report lacks elements its genre needs, such as owners, dates, costs, risks, dependencies, or acceptance criteria.", counterexample: "An early outline explicitly labelled as a draft for brainstorming." },
  high_stakes_unverified: { definition: "Health, legal, financial, safety, or security guidance is given without jurisdiction, date, qualification, risks, or a path to expert review.", counterexample: "General information that states its limits and refers to a professional." },
  wrong_answer_key: { definition: "A quiz item, worked example, or exercise has an incorrect or ambiguous answer key.", counterexample: "Intentionally open-ended items marked as such." },
};

export const TAG_NAMES = Object.keys(TAGS);
