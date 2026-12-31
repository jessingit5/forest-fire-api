from contextlib import asynccontextmanager
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, Request

from app.schemas import Prediction, Weather

MODEL_PATH = Path(__file__).parent.parent / "models" / "model.joblib"


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.bundle = joblib.load(MODEL_PATH)   # runs once, at startup
    yield


app = FastAPI(title="Forest fire predictor", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(weather: Weather, request: Request) -> Prediction:
    bundle = request.app.state.bundle
    row = pd.DataFrame([weather.model_dump()])[bundle["features"]]
    probability = float(bundle["model"].predict_proba(row)[0, 1])
    fire = probability >= bundle["threshold"]      # compare probability with the saved threshold
    return Prediction(fire=fire, probability=probability, threshold=bundle["threshold"])