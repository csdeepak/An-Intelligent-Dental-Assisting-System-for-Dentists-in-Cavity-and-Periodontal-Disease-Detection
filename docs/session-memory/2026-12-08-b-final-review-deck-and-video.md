# 2026-12-08 (b) — Capstone Final Review deck (PPTX + HTML) and the project video

**Session goal:** build the Phase-3 final-review deliverables, as a PPTX and an HTML deck in one
design with the demo inside, plus a 4–5 minute narrated results video embedded in both.

This continues the session recorded in `2026-12-08-repo-revisit-and-venue-reconcile.md` (commit
`b8b7eb6` on `main`). That file covers the repo revisit and the CONECCT deadline. This file
covers the presentation work, which lives on the side branch `review/final-review` (worktree
`.claude/worktrees/final-review`, cut from local `main` at `b8b7eb6`).

## What was done

- **Deck generator** in `presentations/final_review/`:
  - `engine.py` defines one slide model (rect, text, line, image, table, bars, video) and two
    renderers: python-pptx on the PES Phase-3 template master (BLANK layout, with the
    template's own slides dropped), and a self-contained HTML deck (`web.py`: Present / Notes /
    slide list, and a live-demo toggle to `localhost:8501`).
  - `build.py` writes 40 slides when built with `--video`, 39 without. The order follows the
    guideline: problem → survey (47 papers) → referenced papers (objective, method, finding) →
    foundations and gaps → six-stage approach and working principles → the image-blind floor →
    results → comparison with the literature → demo (DENTEX `test_0`) → project video →
    outcomes and next steps → references.
  - Every number names its source in the speaker notes.
- **QA of the deck:**
  - PowerPoint COM render → PDF → contact sheets of every slide;
  - the pptx skill's `validate.py --original template_phase3.pptx` passes;
  - Playwright screenshots of the HTML in scroll mode and present mode.
- **The video** in `presentations/final_review/brag-output/` (brag-slim workflow):
  - 20 scenes and 4 min 47 s, on the same storyline as the deck;
  - edge-tts `en-IN-NeerjaNeural` at +20 %, with captions built from the word timings;
  - the composition is HTML/CSS/JS rendered frame by frame through headless Chrome to H.264;
  - the palette is "Freudian", chosen by Deepak: cream `#f7f7e5`, ink `#020404`, sage `#6b796f`,
    olive `#79876e`, steel `#79909c`;
  - `brag-plan.md` holds the storyboard and the source of each number.
- **Video embed:**
  - PPTX: a python-pptx movie shape with the poster frame;
  - HTML: the MP4 is held as base64 in an inert `<script>` and turned into a `blob:` URL after
    load, so the file stays self-contained and seeking works. The SRT is converted to a WebVTT
    captions track. In present mode, Space plays and pauses the video instead of moving to the
    next slide.
- **Final outputs:**
  - `brag.mp4`: 56.9 MB, 286.8 s, 8,604 frames; the poster is the demo frame at 2:13.6.
  - `brag-deck.mp4`: 23.4 MB at CRF 24. This is the copy embedded in both decks.
  - PPTX: 28.7 MB. PowerPoint COM reads the media shape as a movie, 286,800 ms long.
  - HTML: 39.5 MB.
  - Copies of all of these are in `C:\Users\csdee\Downloads\`.
- **Fix found during frame QA:**
  - **Problem:** the comparison row read "four hospital sites, each reported: +9.28", but +9.28 is the four-site pooled figure.
  - **Fix:** it now reads "site by site · pooled +9.28".
  - **Re-render:** 216–286.8 s, then a rejoin.
- **Render throughput:** each headless-Chrome worker ran at about 0.8 fps, and three workers used only 31 % of the CPU. Eight parallel parts render the full video in about 23 minutes.
- **Not done:** no commits on `review/final-review` yet. Rendered files, assets and
  dataset-derived images are gitignored there.

## Decisions made

- **One slide model, two renderers.** A PPTX and an HTML built separately drift apart; the guideline
  asks for "same design and format".
- **The video is positives only.** Deepak asked for this on 8 Dec: no negatives in this video. It
  therefore leaves out the test_0 miss on tooth 48 and the Stage-4a sensitivity limits. The
  deck keeps every limitation, framed as scope. The video shows no number that contradicts the
  deck. This departs from the usual "limits beside the gains" rule for panel material, by his
  explicit request.
- **Rate +20 % and trimmed narration.** The first narration ran 5.9 min; the brief was 4–5 min.
- **Base64 + blob URL rather than a sibling MP4 file.** The HTML must survive being moved or
  emailed as one file. A data-URI `src` on `<video>` seeks badly in Chrome.
- **The video slide sits at the end of the demo section (slide 35).** It replays the demo run and
  can stand in for the live demo if `app.py` is not running in the room.

## Open questions

- Is the HTML (39.5 MB with the deck copy of the video) acceptable for the panel's channel (email, LMS)?
  If not, the build needs a flag that writes the MP4 beside the HTML instead.
- PowerPoint on the panel machine must play an embedded H.264 MP4. Office 2016+ on Windows does.
  An older Office or a Mac build was not tested.

## Next steps

1. Rehearse with the deck: 40 slides plus the 4:47 video. Decide whether the video opens the talk
   or stays at slide 35.
2. Commit `presentations/final_review/` (generators, README, video sources) on
   `review/final-review` when Deepak asks. Never merge it into `main`.
3. If the branch is pushed, note that it carries `b8b7eb6` (the CONECCT reconcile), which is
   not yet on `origin/main`.
