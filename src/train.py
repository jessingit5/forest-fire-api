from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    confusion_matrix, precision_recall_curve, precision_score, recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from pathlib import Path

import joblib

from src.clean import load_clean

MODEL_PATH = Path(__file__).parent.parent / "models" / "model.joblib"
FEATURES = ["temperature", "rh", "ws", "rain"]   # weather only, see README
TARGET = "fire"
MIN_RECALL = 0.90


def split(df):
    """Train on June to August, test on September. Return (train, test)."""
    train = df[df["month"].isin([6, 7, 8])]
    test = df[df["month"] == 9]
    return train, test


def pick_threshold(y_true, proba, min_recall=MIN_RECALL):
    """Return the HIGHEST cutoff whose recall is still >= min_recall."""
    precision, recall, thresholds = precision_recall_curve(y_true, proba)
    recall = recall[:-1]
    good = thresholds[recall >= min_recall]         
    return float(good.max())

def main():
    train, test = split(load_clean())
    X_train, y_train = train[FEATURES], train[TARGET]

    models = {
        "dummy": DummyClassifier(),
        "logistic": make_pipeline(StandardScaler(), LogisticRegression()),
        "forest": RandomForestClassifier(n_estimators=300, random_state=42),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    for name, model in models.items():
        scores = cross_val_score(model, X_train, y_train, cv=cv, scoring="average_precision")
        print(f"{name:10} {scores.mean():.3f} +/- {scores.std():.3f}")
        
    model = models["forest"]
    proba = cross_val_predict(model, X_train, y_train, cv=cv, method="predict_proba")[:, 1]
    threshold = pick_threshold(y_train, proba)
    print("threshold:", round(threshold, 3))

    
    model.fit(X_train, y_train)

    
    X_test, y_test = test[FEATURES], test[TARGET]
    y_pred = (model.predict_proba(X_test)[:, 1] >= threshold).astype(int)
    print(confusion_matrix(y_test, y_pred))
    print("precision:", round(precision_score(y_test, y_pred), 2))
    print("recall:", round(recall_score(y_test, y_pred), 2))

    
    joblib.dump({"model": model, "threshold": threshold, "features": FEATURES}, MODEL_PATH)
    print("saved to", MODEL_PATH)

if __name__ == "__main__":
    main()
