"""Tests for src/utils/visualization.py: the mask overlay and the two diagnostic plots."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402

from src.utils.visualization import (create_mask_overlay, plot_overlap_distribution,  # noqa: E402
                                     plot_training_history)


# The plots end in plt.show(), which the non-interactive test backend reports as a warning.
pytestmark = pytest.mark.filterwarnings("ignore:FigureCanvasAgg is non-interactive")


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


def crop_and_mask():
    crop = np.full((6, 8), 100, np.uint8)
    crop[0, 0] = 200
    mask = np.zeros((6, 8), np.uint8)
    mask[0, :2] = 255
    return crop, mask


def test_overlay_is_rgb_of_the_crop_size():
    crop, mask = crop_and_mask()
    out = create_mask_overlay(crop, mask)
    assert out.shape == (6, 8, 3) and out.dtype == np.uint8


def test_pixels_outside_the_mask_stay_grey():
    crop, mask = crop_and_mask()
    out = create_mask_overlay(crop, mask)
    assert (out[1:] == 100).all()


def test_masked_pixels_are_tinted_red():
    crop, mask = crop_and_mask()
    out = create_mask_overlay(crop, mask, alpha=0.4)
    assert out[0, 1].tolist() == [220, 40, 40]          # 100 + 120 red; 100 * 0.4 green and blue
    assert out[0, 0].tolist() == [255, 80, 80]          # red saturates at 255 instead of wrapping


def test_overlay_leaves_the_input_crop_unchanged():
    crop, mask = crop_and_mask()
    before = crop.copy()
    create_mask_overlay(crop, mask)
    assert (crop == before).all()


def test_overlap_distribution_is_saved(tmp_path):
    path = tmp_path / "overlap.png"
    plot_overlap_distribution(np.array([0.0, 0.0, 0.004, 0.02, 0.3]), 0.01, save_path=path)
    assert path.stat().st_size > 0


def test_overlap_distribution_with_no_nonzero_scores_still_draws(tmp_path):
    path = tmp_path / "zeros.png"
    plot_overlap_distribution(np.zeros(10), 0.01, save_path=path)
    assert path.exists()


def test_training_history_is_saved(tmp_path):
    path = tmp_path / "history.png"
    plot_training_history({"train_loss": [1.0, 0.6, 0.4], "val_loss": [1.1, 0.8, 0.7],
                           "val_f1": [0.3, 0.5, 0.6]}, save_path=path)
    assert path.stat().st_size > 0


def test_overlap_distribution_accepts_a_plain_list_of_scores(tmp_path):
    # A list is the natural way to collect scores in a loop; the function compared it with a
    # float (`overlaps < 0.05`) and raised TypeError, though its numpy input worked.
    path = tmp_path / "list.png"
    plot_overlap_distribution([0.0, 0.004, 0.02, 0.3], 0.01, save_path=path)
    assert path.stat().st_size > 0
