# 2026-11-24 — Conference venue search against the department's publication guidelines

**Session goal:** at the user's request, search live (Firecrawl) for conferences matching the
10 Oct 2026 department publication guidelines (pasted again this session) — prefer Scopus/WoS
indexed conferences held in India; a conference abroad needs University approval before
submission or any payment; verify indexing per-edition, not by conference name — and report
back concrete details for the venues already named in `transfer.md` §5 plus any better-fitting
alternative.

No models were trained, no metric changed, no code touched. Pure web research plus a
`transfer.md` §5 correction.

## What was done

- Re-read `transfer.md` §5 (publication target) and `research_paper/open_issues.md` item 8 to
  establish the standing plan: IEEE CONECCT 2027, conference-first then a JBHI extension,
  checked against the venues' own pages on 10 Oct 2026.
- Live-fetched `ieee-conecct.org` (not cached — `maxAge: 0`). Found the 10 Oct note's deadline
  was wrong: the home page's own timeline is CFP opens 15 Dec 2026, **submission deadline 15 Feb
  2027**, notification shown as the same date, conference 29–31 Jul 2027, 13th edition. The 10
  Oct note had taken an aggregator site's "15 Dec 2026" at face value; the official site's own
  timeline graphic reads differently and is authoritative.
- The 2027 `tracks/` and `call-for-papers/` pages 404 (not yet published — CFP opens Dec). Used
  CONECCT 2026's live "Common Instructions & Policies" page
  (`2026.connect.ieeebangalore.org/?page_id=52`) as the closest available reference: regular
  track is **6–8 pages** (not 6), double-blind, arXiv-posted papers desk-rejected, no AI-content
  ban stated. CONECCT 2027's own home page shows 18 tracks under 7 focus areas (VLSI, Signals &
  Systems, Communications, Computing & Software, Control & Robotics, Energy & Mobility,
  Education) with AI/ML framed explicitly as "an enabling ingredient... not the headline" — no
  track is named for health/biomedical/imaging, so topical fit is unverified until tracks
  publish.
- Confirmed CONECCT's indexing independently of the organizers' own claim: Web of Science's
  public abbreviated-title list carries an entry for "IEEE CONECCT: IEEE INT CONF ELECT" for a
  past edition — Conference Proceedings Citation Index coverage exists for the series, not just
  a Scopus claim pending IEEE Xplore acceptance.
- Searched broadly for Scopus/WoS-indexed, India-held, topically-closer alternatives. Found and
  checked live:
  - **CVIP** (Computer Vision and Image Processing) — 11th edition is CVIP 2026, NIT Calicut +
    NTNU Norway, 9–12 Dec 2026, Springer LNCS/CCIS, IAPR-endorsed since 2016. **Not usable**: its
    round-2 deadline (extended to 16 Aug 2026) has already passed and the conference is two
    weeks away. CVIP 2027's host is still at the bidding stage (no CFP) — a candidate for a
    *later* iteration of this work, not this submission cycle.
  - **IEEE BECITHCON** — Biomedical Engineering, Computer and Information Technology for Health.
    Strong topical fit (explicit "Biomedical Imaging, Signal & Image Processing" track), but
    hosted in **Dhaka, Bangladesh** (outside India, triggers the University-approval
    requirement), the 2026 edition already happened (4–5 Sep 2026, before this session), and by
    its own numbering (1st 2019, 2nd 2021, 3rd 2024) 2026 would be its ~4th — grade B territory
    even if timing worked.
  - **IC3ECSBHI 2027** (new) — *Cognitive Computing in Engineering, Communications, Sciences and
    Biomedical Health Informatics*, Gautam Buddha University, Greater Noida, India. IEEE
    Conference Record #73802, IEEE UP Section co-sponsor. Live-fetched `ic3ecsbhi.com`: 9–11 Apr
    2027, deadline 31 Dec 2026 (the site's own `registration.html`; some reposted CFPs say 30 Nov
    — the organizer's own page wins), 6 pages (8 with a ₹1,500/page fee), fee ≈₹7,000–11,000.
    **Track SST1 is literally medical imaging** — "AI-Driven Medical Imaging, Diagnostics,
    Feature Extraction and Classification" is a named topic — the best topical match found. But
    it is only the **3rd edition** (grade B, not CONECCT's S-eligible 13th), its Xplore/Scopus
    inclusion is stated as conditional ("subject to meeting IEEE Xplore's scope and quality
    requirements"), and — the finding that matters most for this project — **its CFP states
    "AI-generated or AI-assisted content is strictly prohibited and may lead to immediate
    rejection or withdrawal at any stage."** This project's `research_paper/` draft was built
    substantially with Claude Code / the RCE skill, and `paper/` likewise used AI-assisted
    drafting and citation tooling throughout. Submitting either draft as-is would misrepresent
    authorship under IC3ECSBHI's own stated policy.

## Decisions made

None. This was fact-finding at the user's request, reported back to them and recorded in
`transfer.md` §5 as corrected/new information for the mentor to weigh — no venue was chosen or
ruled out by this session acting alone. The one factual correction applied without needing a
decision: CONECCT 2027's deadline is 15 Feb 2027, not 15 Dec 2026, and its regular track is 6–8
pages, not 6 — both are objective facts from the organizers' own current pages, not judgment
calls.

## Open questions

- Does the department's grade table treat IC3ECSBHI's 3rd-edition status as disqualifying, or is
  a strong topical match (named medical-imaging track) worth a grade-B submission while CONECCT
  remains the S-grade attempt? Only the mentor can weigh this trade-off.
- CONECCT 2027's tracks are not yet published (CFP opens 15 Dec 2026) — whether any 2027 track
  will accept a dental-AI paper at all is unverified; the 2026 theme skewed toward systems/VLSI/
  comms, not health. Recheck once the CFP and tracks pages go live in December.
- IC3ECSBHI's own 1st/2nd editions' actual Xplore/Scopus listing (as opposed to the current
  CFP's forward-looking claim) was not checked — do that before treating it as satisfying
  guideline 5 ("verify the indexing").
- Whether the AI-assistance used to write `research_paper/` and `paper/` is disclosable/
  compliant with *CONECCT's* (not just IC3ECSBHI's) author-ethics policy was not checked this
  session — IEEE's general author-ethics pages were linked but not read for this question.

## Next steps

1. Put the corrected CONECCT timeline and the IC3ECSBHI option to the mentor; get a decision on
   grade-B-vs-S risk tolerance and on the AI-assistance disclosure question before targeting
   either venue.
2. When CONECCT 2027's CFP opens (mid-Dec 2026), re-check its tracks for a health/AI/imaging fit
   and its exact page/format rules before cutting the manuscript.
3. If IC3ECSBHI is pursued despite the AI-content policy, that requires either a materially
   human-rewritten draft or an explicit authorized exception from the organizers — not a default
   path.
4. CVIP 2027 (NIT system, annual, Springer/IAPR, historically Scopus-covered CCIS) is worth
   tracking for a *future* publication cycle once it opens a CFP; not actionable now.
