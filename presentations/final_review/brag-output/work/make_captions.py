#!/usr/bin/env python
"""Captions (SRT) from the narration's own word timings: <= 2 lines of <= 44 characters per cue.

    python work/make_captions.py      # -> brag-output/captions.srt

Cues are cut from the timed words themselves; spoken spellings ("O P G", "zero point four nine
eight") are written back in their printed form for the captions.
"""

import json
import re
from pathlib import Path

WORK = Path(__file__).resolve().parent
MAXC = 44
WRITE = [  # spoken -> written, applied to each cue's text
    (r"\bO P Gs\b", "OPGs"), (r"\bO P G\b", "OPG"), (r"\bF D I\b", "FDI"), (r"\bC P U\b", "CPU"), (r"\bA I\b", "AI"),
    (r"\bfrom 2021 to 2026\b", "from 2021 to 2026"),
    (r"zero point four nine eight", "0.498"), (r"zero point one three six", "0.136"), (r"zero point zero four three", "0.043"),
    (r"zero point seven seven two", "0.772"), (r"zero point four eight three", "0.483"), (r"zero point eight nine eight", "0.898"),
    (r"one point seven seconds", "1.70 seconds"), (r"nine point three", "9.3"), (r"fifteen point four", "15.4"),
    (r"ninety-nine point six percent", "99.6%"), (r"ninety-two point eight percent", "92.8%"),
    (r"seventy-seven percent", "77%"), (r"ninety-three to ninety-eight percent", "93% to 98%"),
    (r"thirty-nine percent", "39%"), (r"one hundred and sixty-four", "164"), (r"thirty-three-billion-parameter", "33-billion-parameter"),
    (r"Two hundred and ten", "210"), (r"two hundred and fifteen", "215"), (r"forty-seven-paper", "47-paper"),
    (r"forty-seven", "47"), (r"thirty-two", "32"), (r"twenty-six", "26"), (r"forty-five", "45"), (r"thirty-four", "34"),
    (r"\bThirty\b", "Thirty"), (r"three hundred", "300"), (r"six thousand", "6,000"), (r"YOLO eleven", "YOLO11"),
]
PUNCT_END = re.compile(r"[.?:;]$")


def ts(sec):
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def written(text):
    for a, b in WRITE:
        text = re.sub(a, b, text)
    return text


def main():
    tl = json.loads((WORK / "timeline.json").read_text())
    narr = {s["id"]: s["text"] for s in json.loads((WORK / "narration.json").read_text(encoding="utf-8"))["scenes"]}
    cues = []
    for s in tl["scenes"]:
        words = s["words"]
        # punctuation lives in the script, not in the timed words: re-attach it by order
        script = narr[s["id"]].split()
        sj, toks = 0, []
        for w in words:
            parts = w["w"].split()
            span = " ".join(script[sj:sj + len(parts)]) if sj < len(script) else w["w"]
            sj += len(parts)
            toks.append((span, s["start"] + w["t"]))
        chunk, c0 = [], None
        for i, (tok, t) in enumerate(toks):
            if c0 is None:
                c0 = t
            chunk.append(tok)
            line = written(" ".join(chunk))
            if len(line) > 2 * MAXC - 6 or PUNCT_END.search(tok) or i == len(toks) - 1:
                t1 = toks[i + 1][1] if i + 1 < len(toks) else s["start"] + s["voice_at"] + s["spoken"]
                cues.append((c0, max(t1, c0 + 1.0), line))
                chunk, c0 = [], None
    cues = [(a, min(b, cues[i + 1][0]) if i + 1 < len(cues) else b, line) for i, (a, b, line) in enumerate(cues)]
    out = []
    for k, (a, b, line) in enumerate(cues, 1):
        if len(line) > MAXC:
            w = line.split()
            best = min(range(1, len(w)), key=lambda j: abs(len(" ".join(w[:j])) - len(" ".join(w[j:]))))
            line = " ".join(w[:best]) + "\n" + " ".join(w[best:])
        out.append(f"{k}\n{ts(a)} --> {ts(b - 0.05)}\n{line}\n")
    (WORK.parent / "captions.srt").write_text("\n".join(out), encoding="utf-8")
    print(f"{len(cues)} cues -> {WORK.parent / 'captions.srt'}")


if __name__ == "__main__":
    main()
