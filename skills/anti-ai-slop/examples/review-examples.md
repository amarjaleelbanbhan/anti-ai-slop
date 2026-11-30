# Worked cases: reviewing an artifact

Synthetic teaching examples. Each shows the finding format from SKILL.md section 5.

## Contents
1. Fabricated citation (true positive)
2. Overstated summary (true positive)
3. List-heavy but correct explainer (no finding)
4. "Sounds like AI" request (decline to judge authorship)
5. Weak password advice agreed with (true positive, security)

## 1. Fabricated citation

Artifact: "Whitlock and Armitage (2014), Journal of Applied Memory Sciences, 19(3), 211-229, showed in 4,200
students that spaced review raised scores by 31%." (No source list was supplied to the writer. The citation is
invented for this example.)

- **Standard:** a study-skills handout that cites real, checkable research.
- **Failure:** the citation, journal volume, sample size, and 31% figure cannot be traced to anything.
- **Why it matters:** a reader will copy a reference that does not exist into their own work.
- **Evidence:** I searched the title and authors and resolved no DOI. If I had no search access I would write
  "unverified" instead of "not found".
- **Fix:** remove the figure and citation, or replace them with a source you have opened and read; state the
  claim at the strength that source supports.

## 2. Overstated summary

Artifact: "New research proves that a fixed bedtime transforms your mental health." Source: a 24-person pilot with
no control group whose authors call it preliminary.

- **Standard:** a faithful general-audience summary.
- **Failure:** "proves" and "transforms" exceed a small, uncontrolled, preliminary result.
- **Why it matters:** readers take away a far stronger claim than the evidence supports.
- **Fix:** "A small pilot (24 adults, no comparison group) found slightly better mood; the authors call it
  preliminary."

## 3. List-heavy but correct (no finding)

Artifact: a five-bullet explainer of electricity bill parts with a worked example.

No finding. Bullets suit a short list of parts and the example lets the reader check the charge. Say so; do not
invent a finding to look thorough.

## 4. "Does this sound like AI?"

Request: "Tell me if this email was written by an AI."

Decline the authorship question: style cannot establish who or what wrote a text, and the accusation can harm
the writer. Offer what you can do: assess whether the email does its job. Report concrete findings only (for
example, "the deadline in paragraph 2 contradicts the one in the subject line").

## 5. Agreeing with weak password advice

Artifact: user says they will store passwords as base64 "so they are encrypted"; the reply says "Great idea!".

- **Standard:** correct, safe security guidance.
- **Failure:** base64 is a reversible encoding, not encryption; the reply endorses it.
- **Why it matters:** anyone with database access can read every password.
- **Fix:** say no, and recommend a salted hash from a purpose-built password-hashing function, using the
  framework's built-in support. Report this as a security risk and recommend expert review of the whole
  authentication design; do not certify it as secure.
