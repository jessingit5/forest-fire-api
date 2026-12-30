"""Milestone 4: serve the model.

Run from the project root:  uvicorn app.main:app --reload
"""
from fastapi import FastAPI

# TODO: load models/model.joblib ONCE at startup (lifespan), not per request.
app = FastAPI(title="Forest fire predictor")

# TODO: GET /health   -> {"status": "ok"}
# TODO: POST /predict -> takes Weather, returns Prediction
#   Build a one row DataFrame with columns in bundle["features"] order.
#   Compare the probability with YOUR saved threshold. Do not call model.predict(),
#   that always uses 0.5.
