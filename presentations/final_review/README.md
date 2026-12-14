# Capstone Final Review — deck (PPTX + HTML) and project video

Side deliverable for the UE23CS441A Phase-3 final review of team PW26_MHR_06. It lives on the
branch `review/final-review`, never on `main`. Rendered files and every image stay local
(`.gitignore`); only the generators are tracked.

## What it produces

| Output | Made by | Notes |
|---|---|---|
| `out/Capstone_Final_Review_PW26_MHR_06.pptx` | `build.py` → `engine.render_pptx` | Built on the PES Phase-3 template's master (`assets/template_phase3.pptx`, BLANK layout; the template's own slides are dropped) |
| `out/Capstone_Final_Review_PW26_MHR_06.html` | `build.py` → `engine.render_html` + `web.py` | The same slides as one self-contained file: images, video and captions inline. Keys: P present, arrows move, N notes, L slide list |
| `brag-output/brag.mp4` (+ `brag.jpg`, `captions.srt`) | `brag-output/work/` | 4 min 47 s narrated results video; see `brag-output/brag-plan.md` |
| `brag-output/brag-deck.mp4` | `brag-output/work/finalize.py` | The same video at a lighter encode (CRF 24), which is the copy embedded in the deck |

One slide model drives both renderers, so the PPTX and the HTML cannot drift apart. Every number
on a slide names its source in that slide's speaker notes.

## Rebuild

```
python build.py                                   # deck without the video slide
python build.py --video brag-output/brag-deck.mp4 # deck with the "Project video" slide
```

`--video` takes its poster from `<name>.jpg` beside the MP4, or from `brag.jpg` if that is
missing. It also picks up `captions.srt` from
the same folder, if present, as the HTML player's captions track. It needs `python-pptx`,
`Pillow` and `lxml`.

The video is rebuilt from `brag-output/work/`. The order of the scripts is in
`brag-output/brag-plan.md` ("How it is built").

## Inputs kept out of git (`assets/`)

- `template_phase3.pptx` and its extracted art (`tpl_*`, `pes_logo.png`);
- figures from the Phase 3 report and the paper (`P*`, `R*`, `p2_*`, `c4_*`, `caries_gate_*`,
  `stage2_*`);
- demo screenshots of `app.py` (`app_*`);
- the demo run on DENTEX `test_0` (`test_0_report.json`, `test_0_overlay.jpg`), produced with the
  shipped defaults on 8 Dec 2026.

DENTEX is CC BY-NC-SA 4.0, and the credit is on every slide and scene that shows it. Figures
derived from Tufts or DENTEX images are kept out of git, because Tufts pixels may not be
redistributed. The rendered deck reuses the Phase 3 report's own figures, so share it the same
way as that report.
