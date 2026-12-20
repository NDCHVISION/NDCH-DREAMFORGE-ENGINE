# Second-check GPT: NDCH Publication Quality Inspection

Owner's set-up, Dec 19, 2026. A ChatGPT project the owner built to double-check Claude's finished work
before anything goes to print, an upload or a listing. It runs the owner's AMEA standard (`docs/AMEA_v2.md`)
as a strict publication inspector.

- **Where:** ChatGPT project "NDCH Publication Quality Inspection Instructions"
  - Project: https://chatgpt.com/g/g-p-6b272b65d6908191a523c259803f5b69-ndch-publication-quality-inspection-instructions/project
  - First chat ("Evaluate this"): https://chatgpt.com/g/g-p-6b272b65d6908191a523c259803f5b69-ndch-publication-quality-inspection-instructions/c/6b272b89-8e74-83ea-b996-0638abd400d4
- **Scope:** global. Any NDCH-family deliverable: KDP and Etsy workbooks, coloring and puzzle books,
  printables, documents, covers. (Videos still go through the `gemini-review` skill, rule 36, because that
  one watches and listens.)
- **Access:** only through the owner's signed-in ChatGPT (Claude in Chrome). The links above do nothing
  without that account, so they are safe to keep in this public repo. Never paste private proof links,
  unreleased art or manuscripts here.

## How Claude uses it

1. Finish the work and pass its own gates first (for books: `quality_gate.py`, `coloring_check.py`, the
   eye audit). The GPT is a second opinion, not the first check.
2. Open the project in the owner's Chrome and start a **new chat inside the project** (one chat per
   deliverable, so findings don't bleed between products).
3. Upload the exact file that would ship. First message: one context line, for example
   "Ages 6 to 10, letter, 98 pages, coloring pages 45 to 83 with blank backs, answers start on page 85."
   Then ask for its verdict (READY TO PRINT / FIX / MAJOR REVISION) and a page-by-page defect table.
4. **Triage every finding against the real files before changing anything:** fixed, or rejected with the
   reason (a hub or repo rule, the owner's approval, or the finding is wrong). The GPT never overrides a
   repo rule, an owner decision or an approved asset, and accepted art is never regenerated on its word.
5. Report to the owner: the verdict, what was fixed, what was rejected and why, and anything still open.
   Log the round in the product's own record (for books: the book's ledger or STATUS.md in SIDEHUSTLE-ENGINE).

## First use

Black History Activity Book for Kids, Vol. 1, complete 98-page review proof (Dec 19, 2026).
