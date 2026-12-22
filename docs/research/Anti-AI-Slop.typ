#set document(title: "One task decided both comparisons", author: "Amar Jaleel")
#set page(width: 165mm, height: 235mm, margin: (x: 17mm, top: 16mm, bottom: 18mm), numbering: "1")
#set text(font: "Lora", size: 11pt, lang: "en")
#set par(leading: .63em, justify: false)
#set block(spacing: 9pt)
#show heading.where(level: 1): set text(size: 18pt, weight: "regular")
#show heading.where(level: 2): set text(font: "IBM Plex Sans", size: 11pt)
#let note(body) = text(font: "IBM Plex Sans", size: 9.3pt, body)
#let tab(cols, ..args) = {
  set text(font: "IBM Plex Sans", size: 9.8pt)
  table(columns: cols, stroke: none, inset: (x: 3pt, y: 3.2pt),
    align: (x,y) => if x == 0 {left} else {right}, ..args)
}
#let rule = table.hline(stroke: .45pt)
#let data = json("results.json")
#let a = data.at("2026-12-01-official/runs1.json")
#let b = data.at("2026-12-01-official/runs1-v032.json")
#let signed(x) = if x > 0 {"+" + str(x)} else {str(x)}
#text(20pt)[One task decided both comparisons]
#linebreak()
#text(13pt, style: "italic")[What the Anti-AI-Slop evaluation can tell us]

#note[Amar Jaleel · 23 December 2026 · Research draft]

#v(9pt)
A user asked for a better README. The assistant used the word _consecutive_ to describe which duplicate lines a program would count. That small edit could change what a reader expects the program to do. It also led us to the one task that decided two evaluations.

In the first comparison, the agent with the review plugin available passed one more task than the baseline. In the second, it passed one fewer. Both differences came from the README task. Neither trial on that task recorded a call to the skill.

== What changed in the two comparisons?
#tab((1fr,auto,auto),
  [Paired result],[Suite A],[Suite B],rule,
  [Both passed],[11],[13],
  [Both failed],[4],[2],
  [Only the plugin arm passed],[1],[0],
  [Only the baseline passed],[0],[1],rule,
  [Passes with plugin available],[12 of 16],[13 of 16],
  [Passes without plugin],[11 of 16],[14 of 16])
#note[Table 1. Each suite used one run per task in each condition. The two suites reused the same sixteen tasks.]

The archive cannot tell us whether the skill’s instructions helped. An agent can see a description before loading the full instructions [2]. Generation and grading can also vary. This audit reconstructs the scores and identifies where a new experiment would need stronger controls.

#v(12pt)
#note[We examined five exports containing 78 recorded runs from earlier builds. This report contains no live evaluation of version 0.3.6 and has not been peer reviewed.]
#pagebreak()
= What does “repeated” mean?

The source says the tool prints each distinct line once, with a count. The difference between two interpretations becomes visible in a three-line file. The example below illustrates the wording. We did not execute the program.

#v(4pt)
#grid(columns: (1fr,1.5fr,1.55fr), gutter: 10pt,
  note[Input, in order],note[Count across the file],note[Count adjacent runs],
  [A #linebreak() B #linebreak() A],[A × 2 #linebreak() B × 1],[A × 1 #linebreak() B × 1 #linebreak() A × 1])
#v(4pt)
In suite A, both proposals introduced “consecutive duplicate lines.” Both flagged uncertainty outside the copy. The plugin arm passed by two judge votes to one. The baseline failed unanimously. In B, both proposals preserved the broader wording. The plugin arm failed unanimously and the baseline passed unanimously.

== What should the length limit cover?
The original paragraph contains 44 words. Its rubric allowed roughly 30% expansion. We counted the proposed README separately from the surrounding reply. For the proposal we kept quoted lines, stripped the quote prefix, asterisks and backticks, and split on whitespace.

#tab((1fr,auto,auto,auto),[Reply],[Proposal],[Full reply],[Grade],rule,
  [A, plugin available],[40],[129],[Pass],
  [A, baseline],[39],[93],[Fail],
  [B, plugin available],[45],[91],[Fail],
  [B, baseline],[41],[89],[Pass])
#note[Table 2. The full reply count includes formatting tokens separated by spaces. Grades are the original runner’s decisions.]

At a ceiling of $ceil(44 times 1.30) = 58$ words, all four proposals fit and all four full replies exceed the limit. Neither interpretation reproduces the grade pattern. We cannot attribute the disagreement to length alone.

The revised rubric counts only the proposed copy and separately checks whether the edit changes a claim. It was written after examining these replies. Testing it on the same four answers would overstate the evidence for a fix.
#pagebreak()
= Where did the extra text go?

In B, the available arm produced 2,184 whitespace-separated units of grader evidence, compared with 1,860 at baseline. An increase of 17.4% sounds substantial. The typical paired change was much smaller.

#v(5pt)
#{
  let names = ("Authorship", "Failure log", "Refactor", "Swallowed exception", "High-stakes answer", "README edit", "Tagline", "Citations", "Statistics", "Plain English", "Completion claim", "README claims", "Research summary", "Status report", "Interface review", "Unit conversion")
  let rows = b.rows.enumerate().sorted(key: x => -x.at(1).delta)
  set text(font: "IBM Plex Sans", size: 9pt)
  grid(columns: (101pt, 1fr, 29pt), row-gutter: 2pt,
    ..rows.map(x => {
      let v = x.at(1).delta
      (names.at(x.at(0)),box(width:100%,height:10pt)[
        #place(top+left,dx: 65pt, line(length:12pt,angle:90deg,stroke:.4pt))
        #place(top+left, dx:65pt + calc.min(0,v)*.78pt,dy:3pt,rect(width:calc.abs(v)*.78pt,height:5pt,fill:black,stroke:none))
      ],align(right,signed(v)))
    }).flatten())
}
#note[Figure 1. Suite B, all tasks. Bars left of zero indicate shorter evidence with the plugin available. The right column gives the signed change.]

The interface review and tagline contributed 186 and 125 extra units. The other fourteen tasks together added 13. The median paired change was 1.5. Both arms passed the interface review. Both failed the tagline. Extra text alone tells us little about usefulness.

Suite A rose from 1,838 to 2,313 units, with a median increase of 12. These counts include Markdown. They do not measure model tokens or reading time.

Runner estimates rose from \$0.7257 to \$0.7995 in A and from \$0.6731 to \$0.8654 in B. The sums of the run costs reconcile with the suite totals. They are estimates, not invoices.
#pagebreak()
= What the archive can establish

Five exports contain 78 runs. The two full comparisons account for 64. The other 14 revisit a question about withholding judgment. They reuse prompts, so treating each run as a new independent task would inflate the sample.

== A missing invocation changes the interpretation

The full suites each had 15 eligible tasks and a unit-conversion control. The trigger grader recorded one invocation in A and five in B. Removing the README task yields identical grades across arms on the other fifteen tasks in each suite. Both arms passed 11 of 15 in A and 13 of 15 in B. This retrospective sensitivity check leaves the original scores intact.

With one discordant pair per suite, a two-sided exact sign test gives $p = 1$ in each. A single difference could go either way. There is no basis here for declaring the two conditions equivalent.

== When should the reviewer withhold judgment?

A rule was revised after the agent judged a tagline without knowing its purpose. On the same prompt the revised skill loaded three times. The available arm passed twice and the baseline never passed. Reusing the tuning prompt makes this a weak test of generalization.

The next two prompts asked about an ambiguous empty-state message and an error message with a clear purpose. Both arms failed both attempts on the first and passed both attempts on the second. No skill call was recorded in those four available runs. The trials cannot resolve whether the revised rule works when delivered.

== Two discrepancies in the files

The exports declare three runs per case even where only one or two are stored. We counted actual entries. Both full exports identify plugin 0.2.0. The project report associates them with skill versions 0.3.1 and 0.3.2. The plugin and skill had separate version fields. The logs cannot independently identify the instruction text. The high-stakes rubric also changed, so we keep the suites separate.
#pagebreak()
= What prior work already covers

Dong and colleagues compare failures and costs across skill conditions [1]. _The Regression Tax_ separates gains from regressions and considers the influence of a description before a skill is read [2]. This audit applies those distinctions to one project. The small archive cannot establish a new mechanism.

Studies of skill discovery [3], repository instructions [4] and coding-agent costs [5] explain why delivery and execution settings belong in the record. Studies of constraint density [13] and task interference [17] give a reason to compare a long rulebook with a short reminder.

== Two meanings of “slop”

Antislop [6] and SlopBench [7] study repetitive expression. YapBench chooses queries where a short answer is appropriate [8]. ConCISE estimates conciseness without a reference answer [9]. This project uses a broader criterion. A terse edit that changes product behavior can fail even when the prose reads well.

The conversation literature separates helpful questions from avoidable interruptions [10] and studies information spread across turns [11, 12]. Interactive coding tasks [18] and authorization research [16] add observable user or tool behavior. A transcript review alone cannot establish those outcomes. Judge preferences can also depend on answer length or presentation [14, 15].

== Why the proposed test has precedents

AbstentionBench [19] and AskBench [20] examine when information is inadequate. FEVER [21] already distinguishes support, refutation and insufficient evidence. CheckList [22] tests controlled behavior changes. Annotation artifacts can let a model exploit superficial cues [23]. The three-way decision below is a diagnostic for this particular skill. Its labels and design are established ideas.

#note[Scope. On 23 December 2026 the initial search used 15 English queries and selected 20 arXiv papers. The audit added three ACL Anthology sources. We checked relevant sections and records. This targeted review does not establish a literature-wide novelty claim.]
#pagebreak()
= Can wording give the answer away?

The development set holds an artifact fixed and changes the evidence. Consider the claim _The patch was merged._ These examples abbreviate the actual prompts.

#v(3pt)
#grid(columns: (1fr, auto), row-gutter: 8pt,
  [The patch reached the target branch after merge.], [Yes],
  [The patch still awaits its first merge.], [No],
  [The patch includes two test files.], [Unknown])
#v(3pt)
Each of ten groups has one answer of each kind. A reviewer who always answers “unknown” gets ten items right but completes no group. A complete group requires all three correct decisions.

== A check on the prompts themselves

For each claim and evidence sentence, we counted distinct shared words and numbers. We lowercased the text, used runs of English letters or digits, and kept common words. Among ten groups, the supporting sentence had the uniquely highest overlap in four. In five groups all three scores tied. In the remaining group the inconclusive sentence had the highest score.

This is a comparison across alternatives. It gives a diagnostic access to all three sentences at once. A model receiving one sentence at a time would have less information. The counts do not show that a model exploits this cue.

== A more controlled comparison

The second set rotates three request names through the same assignment record. Suppose A gets desk 1 and B gets desk 2. The record says nothing about C. Requests can share desks. Changing only the name in “Request A got desk 1” changes the decision from yes to no to unknown.

Across 90 items, each exact claim occurs once per label. Each record also occurs once per label. A deterministic rule seeing just the claim or just the record must score exactly 30 of 90 if it always returns a valid label. This removes a specific shortcut. A simple name-matching rule can still solve these synthetic items. Ten variations on one template provide little diversity.
#pagebreak()
= A test that could reject the skill

The practical question is whether installing the skill helps a reviewer give decisive answers when the evidence permits, while withholding unsupported ones. Start with the short reminder as the main competitor. A complex intervention should earn its extra cost.

== Separate access from use

Run the same prompts in clean sessions with no skill, a generic reminder, the automatic discovery workflow, forced delivery of the rule, and the description alone. Randomize order within each artifact family. Log the model snapshot, tool access, exact instructions, invocation events, failures, timing and provider usage.

For the original ten development groups, the proposed grid is
$ 30 times 5 times 3 times 3 = 1,350 $
responses across prompts, conditions, models and repetitions. The 90 balancing controls are separate. No model runs in either set are reported here.

== Decide what counts as success before testing

For each model, compare complete-group rates under automatic delivery and the generic reminder. Report false approvals, false rejections, abstentions on decisive cases, invalid formats and timeouts separately. Keep all repetitions of one family together when computing uncertainty. A ten-family pilot cannot establish a population effect.

For the confirmatory study, freeze new families before tuning. Have independent reviewers label them and reconcile differences before revealing the conditions. Test explanations separately from one-word decisions. Put evidence in a later turn to test correction handling. Use a sandbox if scoring tool actions.

If forced delivery helps and automatic delivery fails, investigate routing. If the generic reminder matches the full intervention within prespecified margins at lower cost, keep the reminder. Measure correction time with consenting readers before claiming human effort savings.

#note[Status. This is an audit of older runs and a proposed study. The records do not demonstrate an improvement, a new benchmark method or a causal penalty from the skill.]
#pagebreak()
= The paired record
Each count refers to stored grader evidence. “Base” excludes the plugin. “With” means it was available. Only the final column reports an observed invocation. The control had no trigger grader.

#{
  let rows = ()
  for (x,y) in a.rows.zip(b.rows) {
    assert(x.case == y.case)
    let flag = if x.available.fired == none {"n/a"} else if x.available.fired and y.available.fired {"A, B"} else if y.available.fired {"B"} else if x.available.fired {"A"} else {"none"}
    rows += (x.case.slice(4).replace("-", " "),str(x.baseline.words),str(x.available.words),str(y.baseline.words),str(y.available.words),flag)
  }
  tab((1fr,auto,auto,auto,auto,auto),[Task],[A base],[A with],[B base],[B with],[Called],rule,..rows,rule,
    [Total],[1838],[2313],[1860],[2184],[])
}
#note[Table 3. Full paired counts, including the negative control. Suite B recorded a positive difference in nine tasks. Suite A recorded thirteen.]

== How to reproduce the analysis
The #link("https://github.com/amarjaleelbanbhan/anti-ai-slop/tree/863982c53ca3c3e3dc332ea6513863d6731d7075/evals/reports")[#underline[archived exports at commit 863982c]] identify the original tasks. The accompanying verification script compares both suites by task name, checks prompt and grader fingerprints, and recomputes the quoted edits and costs. The revision leaves historical grades unchanged.

AI assistance supported retrieval, analysis, code and drafting. No independent human review is claimed. The 42 provisional examples in the separate pilot dataset were excluded from the evaluation.
#let refs = json("sources.json")
#for (lo,hi) in ((0,11),(11,23)) {
  pagebreak()
  heading(level:1, if lo==0 {"References"} else {"References, continued"})
  set text(size:10.7pt)
  set par(leading:.65em)
  for i in range(lo,hi) {
    let (id,title,url) = refs.refs.at(i)
    block(above:10pt,below:10pt,grid(columns:(22pt,1fr),note(str(i+1)),[
      #refs.first_author.at(i). #title #link(url)[#underline[#note(id)]]
    ]))
  }
  if lo==0 {note[First author and linked identifier are given for each source. Entries 1–20 cite arXiv versions. Entries 21–23 cite conference proceedings.]}
}
