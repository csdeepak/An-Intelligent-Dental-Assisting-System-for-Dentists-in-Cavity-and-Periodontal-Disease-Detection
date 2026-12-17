# Open issues, six-page paper

Sources
- SRC-015 (Ultralytics YOLO11, cite key jocher2024yolo11): software, in no literature index, so M2 stays INSUFFICIENT_EVIDENCE until a named person confirms the reference (Q-005). Its author names match the project's own CITATION.cff, read 14 Dec 2026.
- SRC-014 (OralBBNet, the UFBA-425 dataset): preprint, found in one index.
- Most method papers (bootstrap, random effects, assignment, ResNet) were read as abstracts only.

Waiting on the authors
- Q-001: public address of the repository. The paper gives dates and commit ids.
- Q-002: CPU behind the 1.70 s per image.
- Q-003: whether PES University needs an ethics exemption statement.
- Q-004: AI-use statement. Removed from the paper at the owner's request, 14 Dec 2026. IEEE's conference policy requires
  AI-generated content to be disclosed in the acknowledgments (conferences.ieeeauthorcenter.ieee.org, Submission
  Policies, read 14 Dec 2026), so the authors need wording of their own before submitting to an IEEE venue.
- Q-005: confirm the YOLO11 reference.
- Venue. CONECCT 2027 moved to 30 Apr / 15 Jun / 24-26 Aug 2027; ICICI 2027 is an option. Page limits are assumed.

Not settled by the saved results
- On Ningxia and CariesXrays the cost of miscoded teeth to the placed constant: the releases carry no tooth codes.
- Whether the crop classifier leans on position or fails to transfer outside DENTEX: external runs were saved as counts per image.
- Sex and case selection of the caries cohorts are not described in the paper.

Gate status, 14 Dec 2026 (draft v007)
- Evidence records, citations, numbers, style and the review gate pass with 0 errors. 21 of 22 sources resolved and not retracted.
- Final integrity gate: **blocked**. Six of seven modes are clear on v006; M2 waits for Q-005. v007 changes eleven lines after that check (the four wording repairs it asked for, and trims), so the gate needs one more run on the text with the authors' answers in it.
- Final style gate: **not passed**: the three `[ASK AUTHOR]` markers, and 5,272 words on its own count (tables and captions included) against the 4,300 set with the outline. The binding limit is six pages, which the paper meets.
- Built with tectonic only. A pdfLaTeX build and IEEE PDF eXpress are still to do.
