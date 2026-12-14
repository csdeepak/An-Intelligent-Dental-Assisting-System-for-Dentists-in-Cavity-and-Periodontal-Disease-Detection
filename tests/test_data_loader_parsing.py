"""Tests that call src/data_loader.py itself, on small Tufts-format files written to tmp_path.

tests/test_data_loader.py checks the two conversions by re-doing the arithmetic; these exercise the
functions the pipeline imports: expert.json and teeth_bbox.json parsing, the mask classification and
the three-way join.
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import cv2
import numpy as np

from src.data_loader import (classify_expert_masks, join_all_sources, load_bbox_json,
                             load_expert_json)


def write_json(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def expert_file(tmp_path, items):
    return write_json(tmp_path / "expert.json",
                      [{"External ID": eid, "Description": d} for eid, d in items])


def bbox_file(tmp_path, images):
    """images: {external_id: [(title, [y1, x1, y2, x2]), ...]}"""
    return write_json(tmp_path / "teeth_bbox.json", [
        {"External ID": eid,
         "Label": {"objects": [{"title": t, "bounding box": b} for t, b in objs]}}
        for eid, objs in images.items()])


def mask_dir(tmp_path, masks):
    """masks: {file name: number of non-zero pixels}"""
    d = tmp_path / "mask"
    d.mkdir()
    for name, n in masks.items():
        m = np.zeros((20, 30), np.uint8)
        m.flat[:n] = 255
        assert cv2.imwrite(str(d / name), m)
    return d


def test_expert_json_is_keyed_by_the_external_id_stem(tmp_path):
    df = load_expert_json(expert_file(tmp_path, [("53.JPG", "bone loss"), ("100.jpg", "")]))
    assert list(df["stem"]) == ["53", "100"]
    assert list(df["description"]) == ["bone loss", ""]


def test_expert_json_missing_description_reads_as_empty(tmp_path):
    path = write_json(tmp_path / "expert.json", [{"External ID": "7.JPG"}])
    assert load_expert_json(path)["description"].tolist() == [""]


def test_bbox_corners_become_x_y_w_h(tmp_path):
    df = load_bbox_json(bbox_file(tmp_path, {"1.JPG": [("3", [50, 100, 300, 200])]}))
    row = df.iloc[0]
    assert (row.stem, row.tooth_id) == ("1", "3")
    assert (row.x, row.y, row.w, row.h) == (100, 50, 100, 250)


def test_bbox_titles_are_stripped_and_short_boxes_skipped(tmp_path):
    df = load_bbox_json(bbox_file(tmp_path, {"2.JPG": [(" 14 ", [0, 0, 10, 10]),
                                                       ("15", [0, 0, 10])]}))
    assert df["tooth_id"].tolist() == ["14"]


def test_bbox_images_without_objects_are_skipped(tmp_path):
    path = write_json(tmp_path / "teeth_bbox.json", [
        {"External ID": "1.JPG", "Label": {}},
        {"External ID": "2.JPG", "Label": {"objects": [{"title": "8",
                                                         "bounding box": [1, 2, 3, 4]}]}}])
    assert load_bbox_json(path)["stem"].tolist() == ["2"]


def test_masks_are_classified_as_empty_or_annotated(tmp_path):
    df = classify_expert_masks(mask_dir(tmp_path, {"1.png": 0, "2.png": 17}))
    got = {r.stem: (bool(r.mask_empty), r.mask_nonzero_pixels) for r in df.itertuples()}
    assert got == {"1": (True, 0), "2": (False, 17)}


def test_files_that_are_not_images_are_ignored(tmp_path):
    d = mask_dir(tmp_path, {"1.png": 5})
    (d / "notes.txt").write_text("not a mask", encoding="utf-8")
    assert classify_expert_masks(d)["stem"].tolist() == ["1"]


def test_join_keeps_only_images_with_all_three_sources(tmp_path):
    expert = load_expert_json(expert_file(tmp_path, [("1.JPG", "a"), ("2.JPG", "b")]))
    bbox = load_bbox_json(bbox_file(tmp_path, {"1.JPG": [("3", [0, 0, 10, 10]),
                                                         ("4", [0, 10, 10, 20])],
                                               "3.JPG": [("5", [0, 0, 10, 10])]}))
    masks = classify_expert_masks(mask_dir(tmp_path, {"1.png": 3, "2.png": 0, "3.png": 0}))
    merged, stems = join_all_sources(expert, bbox, masks)
    assert stems == {"1"}
    assert merged["tooth_id"].tolist() == ["3", "4"]
    assert set(merged["description"]) == {"a"}
    assert merged["mask_nonzero_pixels"].tolist() == [3, 3]


def test_empty_inputs_keep_their_columns_and_join_to_nothing(tmp_path):
    # An annotation file with no usable boxes, or a mask folder with no images, used to give a
    # DataFrame with no columns at all, and join_all_sources then failed with KeyError: 'stem'.
    expert = load_expert_json(write_json(tmp_path / "expert.json", []))
    bbox = load_bbox_json(bbox_file(tmp_path, {"1.JPG": []}))
    masks = classify_expert_masks(mask_dir(tmp_path, {}))
    assert list(expert.columns) == ["stem", "description"]
    assert list(bbox.columns) == ["stem", "tooth_id", "x", "y", "w", "h"]
    assert list(masks.columns) == ["stem", "mask_path", "mask_empty", "mask_nonzero_pixels"]
    merged, stems = join_all_sources(expert, bbox, masks)
    assert stems == set() and merged.empty
    assert "description" in merged.columns and "mask_empty" in merged.columns


def test_a_box_with_more_than_four_values_is_skipped_not_fatal(tmp_path):
    # Short boxes were skipped but long ones reached the 4-way unpacking and raised ValueError,
    # stopping the whole file on one malformed record.
    df = load_bbox_json(bbox_file(tmp_path, {"1.JPG": [("3", [0, 0, 10, 10, 99]),
                                                       ("4", [0, 10, 10, 20])]}))
    assert df["tooth_id"].tolist() == ["4"]
