# Final-review video — plan and evidence

**What it is:** a 4 min 47 s narrated, captioned results video for the Capstone Final Review
(PW26_MHR_06). It follows the same storyline as the final-review deck
(`../out/Capstone_Final_Review_PW26_MHR_06.pptx` / `.html`): problem → prior work → gaps →
approach → demo → results → outcome. The deck embeds it as the "Project video" slide.
**Brief from the team (8 Dec 2026):** 4–5 minutes; simple, effective, results-forward; a light
theme; **positives only**: the limitations stay in the deck, the report and the paper, not in this
video.
**Tone:** `polished`. Calm and evidential, with short holds, one idea per scene and a count-up on
every headline number. It is not a launch video. The brag 15–25 s rule was set aside because the
team asked for 4–5 minutes.
**Format:** 1920×1080, 30 fps, H.264 + AAC, with the captions as a soft subtitle track and also as
`captions.srt`. Narration is `en-IN-NeerjaNeural` (edge-tts, rate +20 %). The music bed is
synthesized locally.
**Palette:** "Freudian" from the team's three swatches: cream `#f7f7e5` as the base, ink
`#020404`, sage `#6b796f`, olive `#79876e` and steel `#79909c`, plus tints derived from those
five. Type is Georgia for display, Segoe UI for text and Consolas for data.

## How it is built (`work/`)

| Step | Script | Output |
|---|---|---|
| Narration → audio + word timings → scene timeline | `make_voice.py` (reads `narration.json`) | `voice/*.mp3`, `timeline.json` |
| Demo run + DENTEX label → composition data | `prep_data.py` | `site/data.js`, `site/assets/opg.jpg` |
| Composition, each frame a pure function of t | `site/index.html`, `style.css`, `app.js` | — |
| Headless Chrome over CDP → ffmpeg (three parallel parts, then concat) | `render.mjs` | `video_silent.mp4`, review stills |
| Voice on the timeline + ducked synthesized pad | `mix_audio.py` | `mix.wav` |
| Captions from the word timings, with the script's punctuation | `make_captions.py` | `../captions.srt` |
| Poster as frame 0, loudness normalisation, mux with soft subtitles; a lighter copy for the deck | `finalize.py 133.6` | `../brag.mp4`, `../brag.jpg`, `../brag-deck.mp4` |

Rebuild: `make_voice.py` → `prep_data.py` → `node render.mjs video …` (parts) → concat →
`mix_audio.py` → `make_captions.py` → `finalize.py 133.6`. Then, from
`presentations/final_review/`, run `python build.py --video brag-output/brag-deck.mp4` to put it
in the deck. The poster is the settled demo frame at 2:13.6.

## The image

The image is DENTEX `test_0`. It is held out from every training split. The licence is CC BY-NC-SA
4.0 and the credit is on screen. The run is the deck's demo run of 8 Dec 2026
(`assets/test_0_report.json`, shipped defaults): 30 teeth, 30 distinct FDI codes, no duplicates,
4 teeth flagged for caries (26, 36, 45 and 46), and tooth 45 graded deep. The DENTEX caries
annotation polygons for 26 and 45 are drawn from the image's own label file. The image and its
derived assets are kept out of git (`.gitignore`).

## Storyboard (starts from `timeline.json`)

| # | Scene | Starts at | On screen |
|---|---|---|---|
| 1 | Title | 0:00 | Logo, title and team over a faint OPG; a scan line |
| 2 | Problem | 0:09 | The OPG with quadrant lines; a magnifier passes over 46 → 36 → 26 |
| 3 | Goal | 0:22 | Tooth 45: box → FDI code → "found · lesion detector, score 0.66" → severity |
| 4 | Survey | 0:36 | 47 papers as year columns (2021–2026) and six category chips |
| 5 | Referenced papers | 0:50 | Four cards: Ayhan 2025 (F1 0.830), Asci 2024 (F1 0.8675), CariesXrays 2024 (6,000 OPGs, AP50 84.1), Tuzoff 2019 (0.98) |
| 6 | Gaps | 1:07 | Six capabilities × seven studies; only "This project" fills the row |
| 7 | The floor | 1:21 | A 32-tooth chart lights the same 8 molars; F1 0.320 from position alone; the closed-form rule |
| 8 | Pipeline | 1:37 | Six nodes; a packet travels the rail and each node turns olive |
| 9 | Demo | 1:59 | Camera zooms into the dentition; 30 FDI tags in arch order; 4 caries pills; the expert polygons on 26 and 45 get ✓ |
| 10 | Report | 2:15 | Tooth 45's JSON record types out; 1.70 s per OPG on a CPU; browser demo and Docker |
| 11 | Floor cleared | 2:28 | F1 0.498 against 0.358 and 0.320; +13.94 [+9.63, +18.15] |
| 12 | Against a 33 B VLM | 2:44 | 0.498 vs Qwen-32B 0.246; squares drawn to scale for 95.34 M vs 33.45 B (351× smaller) |
| 13 | External sites | 2:55 | Ningxia: 0.684 with 1,465 flags vs 0.591 with 2,410; +9.28 [+4.72, +13.73]; CariesXrays +15.38 |
| 14 | Numbering | 3:11 | Detection 99.6 %; end to end 92.8 % [90.6, 94.9]; 58.4 → 92.8 (+34.4); UFBA-425 77.2 % |
| 15 | Trust | 3:29 | ECE 0.136 → 0.043; at 75 % coverage, 0.932 → 0.980 |
| 16 | Severity and bone loss | 3:44 | Macro-F1 0.772 [0.711, 0.828] vs 0.483; BRAR AUC 0.898 vs 0.813 |
| 17 | Compared with the literature | 4:00 | Four contrasts: the literature vs our project |
| 18 | Outcomes | 4:15 | Assistant, survey, Phase 3 report, CONECCT 2027 paper; 210 tests; 215/215 numbers verified |
| 19 | Next | 4:31 | Periodontal landmarks, saliency, a reader study |
| 20 | Close | 4:39 | The tagline and thank you |

## Sources for every number

| Number | Source |
|---|---|
| F1 0.498, floors 0.358 / 0.320, Δ and CIs | `docs/results/model_metrics.md` (lesion detector); `research_paper/paper.md` §VI |
| Crop classifier 0.362; Qwen-32B 0.246; 33.45 B parameters | `model_metrics.md`; `paper.md` §VI-B |
| 95.34 M parameters; 1.70 s per OPG on a CPU | Phase 3 report, system chapter; `paper.md` |
| Ningxia 0.684 / 1,465 vs 0.591 / 2,410; +9.28; CariesXrays +15.38 | `model_metrics.md`; `paper.md` external-validation table |
| Numbering 99.6 %, 92.8 % [90.6, 94.9], +34.40, UFBA-425 77.2 % | `model_metrics.md` (numbering) |
| ECE 0.136 → 0.043; 0.932 → 0.980 at 75 % coverage | `model_metrics.md` (calibration, abstention) |
| Severity macro-F1 0.772 [0.711, 0.828] vs 0.483 | `model_metrics.md` (Stage-3b v2) |
| BRAR AUC 0.898 vs 0.813 | `docs/results/RESULTS_LOG.md` (BRAR Target B entry) |
| 47 papers and their split by year and category | The survey repository and the Phase 3 report, chapter 2 |
| The four referenced papers' figures | Their own papers, as cited in the deck's referenced-paper slides |
| 210 tests; 215/215 numbers verified | Phase 3 report; `transfer.md` |
| The demo run on test_0 | `assets/test_0_report.json` and the DENTEX label file |

## What the video leaves out, by request

These stay in the deck, the report and the paper:

- the third expert caries tooth on test_0 (48), which the run does not flag;
- the sensitivity limits of the Stage-4a flag.

The video makes no claim that contradicts them. Every number shown is a measured value with its
interval where the deck has one.
