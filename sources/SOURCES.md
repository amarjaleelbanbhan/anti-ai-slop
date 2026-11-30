# Sources

The register is `source-register.csv`, with one row per source. It records the source type, dates, URL or DOI,
**what this project actually verified and how**, the claims it supports, its limitations, and its license or
reuse status. `RESEARCH.md` shows how the sources are used.

## Verification levels used in the register
- **Verified:** the page was opened and read during research. It may still be an abstract page only, which is noted.
- **Partial:** the metadata and claims come from search results that link to the primary source, but the page
  itself was not read.
- **Not verified:** the page was blocked or empty, or was not checked. Do not cite it as verified.
- **Read; leads only:** a local secondary compilation. Its figures must be checked at the primary source.

`tools/kb/kb.py validate` uses these levels. A knowledge-base pattern can claim `high` confidence or the
`external_evidence` basis only if it cites a source marked Verified or Partial. The local files S18–S21 never count.
This checks that a source exists in the register at that level. It does not check that the source supports the pattern.

## Rules for adding a source
- Open the primary source if at all possible. Record the access date.
- Separate peer-reviewed work, preprints, official documentation, vendor material, news, and community discussion.
- Never paraphrase a source more strongly than it states its own finding.
- Do not copy text from a source into the repository beyond a short attributed quote. Most sources are
  "cite only".
- If a source turns out to be wrong or misattributed, keep the row and explain it in `notes`.
