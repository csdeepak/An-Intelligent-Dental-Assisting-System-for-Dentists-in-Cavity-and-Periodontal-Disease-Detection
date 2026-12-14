"""Tests for the Stage-2 assignment on saved scores (src/fdi_head_inference.assign_from_scores).

The forward pass needs the trained head; the assignment itself is pure numpy, so it is tested here on
hand-built joint log-probability matrices. Column k of `joint` is the code FDI_CODES[k].
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import numpy as np
import pytest

from src.fdi_head_inference import FDI_CODES, LOW_CONFIDENCE, assign_from_scores

FLOOR = np.log(1e-6)


def col(fdi):
    return FDI_CODES.index(fdi)


def scores(rows):
    """rows: one dict {fdi: probability} per box -> (joint, lq, lp, boxes)."""
    joint = np.full((len(rows), 32), FLOOR)
    for i, row in enumerate(rows):
        for fdi, p in row.items():
            joint[i, col(fdi)] = np.log(p)
    boxes = [[10 * i, 0, 10 * i + 8, 20] for i in range(len(rows))]
    return joint, np.zeros((len(rows), 4)), np.zeros((len(rows), 8)), boxes


def test_fdi_codes_are_the_32_permanent_codes_in_quadrant_order():
    expected = [q * 10 + p for q in (1, 2, 3, 4) for p in range(1, 9)]
    assert FDI_CODES == expected


def test_low_confidence_threshold_is_the_fixed_heuristic():
    # Documented as fixed, never tuned on an evaluation set (module comment, RESULTS_LOG 2026-08-24d).
    assert LOW_CONFIDENCE == 0.30


def test_empty_detections_give_an_empty_result():
    joint, lq, lp, _ = scores([])
    assert assign_from_scores(joint.reshape(0, 32), lq, lp, [], 100, 50) == []


def test_each_tooth_takes_its_best_code_when_there_is_no_conflict():
    joint, lq, lp, boxes = scores([{17: 0.9}, {16: 0.8}, {36: 0.7}])
    out = assign_from_scores(joint, lq, lp, boxes, 100, 50)
    assert [r["fdi"] for r in out] == [17, 16, 36]
    assert [r["index"] for r in out] == [0, 1, 2]
    assert all(r["flags"] == [] for r in out)


def test_fields_are_derived_from_the_chosen_code():
    joint, lq, lp, boxes = scores([{46: 0.85}])
    (r,) = assign_from_scores(joint, lq, lp, boxes, 100, 50)
    assert (r["fdi"], r["quadrant"], r["position"]) == (46, 4, 6)
    assert r["confidence"] == round(0.85, 4)


def test_one_to_one_resolves_a_shared_favourite_and_flags_the_loser():
    # Both teeth look most like 17; the matching gives 17 to the surer one and 16 to the other.
    joint, lq, lp, boxes = scores([{17: 0.9, 16: 0.05}, {17: 0.6, 16: 0.35}])
    out = assign_from_scores(joint, lq, lp, boxes, 100, 50)
    assert [r["fdi"] for r in out] == [17, 16]
    assert out[0]["flags"] == []
    assert "reassigned_by_one_to_one" in out[1]["flags"]


def test_plain_argmax_allows_the_duplicate_one_to_one_forbids():
    joint, lq, lp, boxes = scores([{17: 0.9, 16: 0.05}, {17: 0.6, 16: 0.35}])
    out = assign_from_scores(joint, lq, lp, boxes, 100, 50, one_to_one=False)
    assert [r["fdi"] for r in out] == [17, 17]
    assert all("reassigned_by_one_to_one" not in r["flags"] for r in out)


def test_low_confidence_flag_marks_a_joint_probability_below_the_threshold():
    joint, lq, lp, boxes = scores([{21: 0.29}, {22: 0.31}])
    out = assign_from_scores(joint, lq, lp, boxes, 100, 50)
    assert "low_confidence" in out[0]["flags"]
    assert "low_confidence" not in out[1]["flags"]


def test_one_to_one_codes_are_unique_however_the_scores_collide():
    rng = np.random.default_rng(0)
    raw = rng.random((32, 32))
    joint = np.log(raw / raw.sum(axis=1, keepdims=True))
    boxes = [[i, 0, i + 1, 1] for i in range(32)]
    out = assign_from_scores(joint, np.zeros((32, 4)), np.zeros((32, 8)), boxes, 100, 50)
    codes = [r["fdi"] for r in out]
    assert sorted(codes) == FDI_CODES


def test_more_detections_than_codes_leaves_the_extra_ones_unassigned():
    rng = np.random.default_rng(1)
    raw = rng.random((33, 32))
    joint = np.log(raw / raw.sum(axis=1, keepdims=True))
    boxes = [[i, 0, i + 1, 1] for i in range(33)]
    out = assign_from_scores(joint, np.zeros((33, 4)), np.zeros((33, 8)), boxes, 100, 50)
    unassigned = [r for r in out if r["fdi"] is None]
    assert len(unassigned) == 1
    assert unassigned[0]["flags"] == ["unassigned_no_code_left"]
    assert unassigned[0]["confidence"] == 0.0
    assert sorted(r["fdi"] for r in out if r["fdi"] is not None) == FDI_CODES


def test_structural_post_pass_requires_the_one_to_one_result():
    joint, lq, lp, boxes = scores([{17: 0.9}])
    with pytest.raises(ValueError, match="one-to-one"):
        assign_from_scores(joint, lq, lp, boxes, 100, 50, one_to_one=False,
                           assignment="structural-dp")
