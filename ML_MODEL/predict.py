"""
predict.py
----------
Small helper module that loads the trained model + vectorizer and
exposes a single function: predict_job(text) -> (label, confidence)

label       : "FAKE" or "REAL"
confidence  : probability (0-1) of the predicted class
"""

import os
import pickle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
VECTORIZER_PATH = os.path.join(BASE_DIR, "vectorizer.pkl")

_model = None
_vectorizer = None


def _load():
    """Load model + vectorizer into memory once (simple caching)."""
    global _model, _vectorizer
    if _model is None or _vectorizer is None:
        with open(MODEL_PATH, "rb") as f:
            _model = pickle.load(f)
        with open(VECTORIZER_PATH, "rb") as f:
            _vectorizer = pickle.load(f)
    return _model, _vectorizer


def predict_job(text: str):
    """
    Predict whether a job post is FAKE or REAL.

    Returns:
        label (str): "FAKE" or "REAL"
        confidence (float): probability of predicted class (0 to 1)
    """
    model, vectorizer = _load()
    X = vectorizer.transform([text])
    pred = model.predict(X)[0]
    proba = model.predict_proba(X)[0]
    confidence = proba[pred]
    label = "FAKE" if pred == 1 else "REAL"
    return label, float(confidence)
