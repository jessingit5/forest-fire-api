"""Milestones 2 and 3: pick a model, pick a cutoff, save both.

Run from the project root:  python -m src.train
"""
from pathlib import Path

import joblib

from src.clean import load_clean

MODEL_PATH = Path(__file__).parent.parent / "models" / "model.joblib"
FEATURES = ["temperature", "rh", "ws", "rain"]   # weather only, see README
TARGET = "fire"
MIN_RECALL = 0.90


def split(df):
    """Train on June to August, test on September. Return (train, test)."""
    # TODO
    raise NotImplementedError("Milestone 2")


def pick_threshold(y_true, proba, min_recall=MIN_RECALL):
    """Return the HIGHEST cutoff whose recall is still >= min_recall."""
    # TODO: precision_recall_curve gives you recall at every cutoff.
    # Careful: its recall array is one longer than its thresholds array.
    raise NotImplementedError("Milestone 3")


def main():
    train, test = split(load_clean())

    # TODO Milestone 2: on TRAIN only, use cross_val_score to compare
    #   DummyClassifier, scaled LogisticRegression, one tree model.
    # TODO Milestone 3: get out-of-fold probabilities for the winner with
    #   cross_val_predict(..., method="predict_proba"), then pick_threshold.
    # TODO: fit the winner on all of TRAIN.
    # TODO: print the confusion matrix, precision and recall on TEST. Once.
    # TODO: save it:
    # joblib.dump({"model": model, "threshold": threshold, "features": FEATURES}, MODEL_PATH)
    raise NotImplementedError("Milestones 2 and 3")


if __name__ == "__main__":
    main()
