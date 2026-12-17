#!/usr/bin/env python
"""Composition data for the final-review video: timeline + the demo run on DENTEX test_0.

    python work/prep_data.py          # -> work/site/data.js, work/site/assets/opg.jpg

Inputs (all local, gitignored under site/assets/):
  test_0_report.json   the shipped pipeline's report for DENTEX test_0 (run of 8 Dec 2026)
  _test_0_src.png      the DENTEX image itself (CC BY-NC-SA 4.0)
  _test_0_label.json   its DENTEX annotation (labelme polygons; class "1-..." is caries)
"""

import json
from pathlib import Path

from PIL import Image

WORK = Path(__file__).resolve().parent
SITE = WORK / "site"
A = SITE / "assets"


def main():
    tl = json.loads((WORK / "timeline.json").read_text())
    rep = json.loads((A / "test_0_report.json").read_text(encoding="utf-8"))
    lab = json.loads((A / "_test_0_label.json").read_text(encoding="utf-8"))

    im = Image.open(A / "_test_0_src.png").convert("RGB")
    W, H = im.size
    im.resize((2000, round(H * 2000 / W)), Image.LANCZOS).save(A / "opg.jpg", quality=90)

    teeth = []
    for t in rep["teeth"]:
        c = t["caries"]
        teeth.append({"fdi": t["fdi"], "box": [round(v, 1) for v in t["bbox_xyxy"]],
                      "det": t["detection_confidence"], "fdiConf": t["fdi_confidence"],
                      "unsure": t["fdi_confidence"] < 0.30, "caries": c["finding"],
                      "lesion": c["gate_confidence"], "sev": c["severity"],
                      "sevConf": c["severity_confidence"]})
    # expert caries polygons (DENTEX class 1); the label text is "<class>-<name>-<fdi>"
    gt = []
    for s in lab["shapes"]:
        cls, fdi = s["label"].split("-")[0], int(s["label"].rsplit("-", 1)[1])
        if cls == "1":
            gt.append({"fdi": fdi, "pts": [[round(x, 1), round(y, 1)] for x, y in s["points"]]})
    t45 = next(t for t in rep["teeth"] if t["fdi"] == 45)
    record = {"fdi": 45, "quadrant": t45["quadrant"], "position": t45["position"],
              "bbox_xyxy": [round(v) for v in t45["bbox_xyxy"]],
              "fdi_confidence": t45["fdi_confidence"],
              "detection_confidence": t45["detection_confidence"],
              "caries": {"finding": t45["caries"]["finding"],
                         "gate_confidence": t45["caries"]["gate_confidence"],
                         "severity": t45["caries"]["severity"],
                         "severity_confidence": t45["caries"]["severity_confidence"]},
              "assessable": t45["assessable"]}
    data = {"timeline": tl, "image": {"w": W, "h": H, "src": "assets/opg.jpg"},
            "teeth": teeth, "gt": gt, "record": record, "schema": rep["schema_version"],
            "summary": {"teeth": len(teeth), "codes": len({t["fdi"] for t in teeth}),
                        "flagged": sum(t["caries"] != "no_caries" for t in teeth)}}
    (SITE / "data.js").write_text("window.DATA = " + json.dumps(data) + ";\n", encoding="utf-8")
    print(f"data.js: {len(teeth)} teeth, {data['summary']['codes']} codes, "
          f"{data['summary']['flagged']} flagged, gt caries on {[g['fdi'] for g in gt]}; total {tl['total']} s")


if __name__ == "__main__":
    main()
