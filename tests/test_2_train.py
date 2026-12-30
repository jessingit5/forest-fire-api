import joblib
import numpy as np
import pytest

from src.clean import load_clean
from src.train import FEATURES, MODEL_PATH, pick_threshold, split


def test_split_is_by_time():
    train, test = split(load_clean())
    assert set(train["month"]) == {6, 7, 8}
    assert set(test["month"]) == {9}
    assert (len(train), len(test)) == (184, 60)


def test_pick_threshold():
    y = np.array([0, 0, 1, 0, 1, 1, 1])
    p = np.array([0.1, 0.2, 0.3, 0.4, 0.6, 0.8, 0.9])
    assert pick_threshold(y, p, min_recall=0.75) == pytest.approx(0.6)
    assert pick_threshold(y, p, min_recall=1.0) == pytest.approx(0.3)


def test_saved_bundle():
    assert MODEL_PATH.exists(), "run: python -m src.train"
    bundle = joblib.load(MODEL_PATH)
    assert bundle["features"] == FEATURES
    assert 0 < bundle["threshold"] < 1
    assert hasattr(bundle["model"], "predict_proba")
