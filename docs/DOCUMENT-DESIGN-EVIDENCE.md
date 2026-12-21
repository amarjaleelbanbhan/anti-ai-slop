# Reported document design failures

These are sourced reports of work failing a user need. They are not validated detection rules, prevalence estimates, or evidence of AI authorship. The [design standards](../skills/anti-ai-slop/references/document-design.md) explain how to build and verify the document.

## A slide looks editable, but its words are pixels

- **Firsthand report:** [A university design instructor's export test](https://note.com/enspire/n/n171335e6fa8c) found that the PPTX contained pasted slide images rather than directly editable text.
- **Second firsthand report:** [A separate author's export walkthrough](https://note.com/yashikob/n/ncbf27ed8cf48) showed the entire slide selecting as one object. The author develops a converter, so this is evidence of the described export, not an independent endorsement of the converter.
- **Boundary:** [Google's current slide export documentation](https://support.google.com/gemininotebook/answer/16757456) confirms export and slide revision features; it does not establish that every export flattens text today. Do not infer behavior from the file extension or from older user reports alone.
- **Check:** In the slide editor, replace one word in a heading and verify only that word changes. For a PDF intended for searchable reading, select or extract a caption and a worked equation, and verify reading order separately. OCR may restore search without creating editable slide objects.
- **Correction:** Deliver text and formulas as native elements where editability or access requires it, with meaningful alternatives for diagrams. A reference screenshot or intentionally image-only poster is not a failure if editable or accessible content is provided where needed. [W3C's Images of Text guidance](https://www.w3.org/WAI/WCAG22/Understanding/images-of-text.html) explains why customizable text matters on the web; it is not a PDF compliance test.
