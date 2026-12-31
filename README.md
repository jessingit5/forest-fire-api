# Forest Fire Predictor

An API that takes today's weather (temperature, humidity, wind, rain) and predicts whether it is a fire day. It covers the whole path: messy raw CSV, cleaning, model training, a FastAPI service and a Docker image.

The biggest surprise was that a one-line rule, "no rain means fire", caught more fires than my model on the test month. [What I learned](#what-i-learned) explains why.

```
raw CSV -> src/clean.py -> src/train.py -> models/model.joblib -> app/main.py -> Docker
```

**Built with:** Python 3.13, pandas, scikit-learn, FastAPI, Pydantic, Docker, pytest

## Quick start

Needs Python 3.11 or newer (developed on 3.13). Docker is only needed for the container.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

python -m src.train                # trains and saves models/model.joblib
python -m pytest                   # 15 tests
uvicorn app.main:app --reload      # http://localhost:8000/docs
```

The trained model is not stored in git, so run `python -m src.train` before the tests, the API or the Docker build.

### Docker

```bash
docker build -t fire-api .
docker run --rm -p 8000:8000 fire-api
```

The container runs as a non-root user.

## API

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | Returns `{"status": "ok"}` |
| POST | `/predict` | Takes the weather, returns a prediction |

| Input | Unit | Allowed range |
|---|---|---|
| `temperature` | Celsius | -20 to 60 |
| `rh` | relative humidity, % | 0 to 100 |
| `ws` | wind speed, km/h | 0 to 150 |
| `rain` | mm | 0 to 500 |

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"temperature": 38, "rh": 30, "ws": 15, "rain": 0}'
```

The response has three fields:

| Field | Meaning |
|---|---|
| `fire` | `true` if the probability is at or above the threshold |
| `probability` | The model's fire probability, 0 to 1 |
| `threshold` | The cutoff saved during training, about 0.5 |

Missing or impossible values (such as 140% humidity) get a 422 error.

## The data

244 daily records from June to September 2012, for two regions of Algeria: Bejaia and Sidi Bel-abbes. 138 days are labeled fire and 106 not fire.

The raw file needed some work:
- It is two tables stacked in one CSV, each with its own title and header row
- Labels have trailing spaces, so `"fire   "` does not equal `"fire"`
- One row is missing a comma, so two values share a cell (`14.6 9`). I repaired it instead of dropping it.

## Approach

**Weather only.** The dataset also has fire weather index codes such as FFMC. I left them out. FFMC is a fire danger score already calculated from weather, and the single rule `ffmc >= 80` gets 97% accuracy with no ML. A model using it would mostly copy that formula. Raw weather is also something an API user can easily look up.

**Split by time.** I trained on June to August (184 days) and tested on September (60 days). A random split would put neighboring days on both sides and make the score look better than it is.

**Model choice.** 5-fold cross-validation on the training months:

| Model | Average precision |
|---|---|
| Dummy baseline | 0.625 +/- 0.007 |
| Logistic regression | 0.926 +/- 0.047 |
| **Random forest** | **0.957 +/- 0.037** |

The gap between the last two is smaller than the variation between folds, so this is a lean toward the forest, not proof.

**Cutoff.** A missed fire is worse than a false alarm. I picked the highest cutoff that still gave at least 0.90 recall on out-of-fold training predictions.

## Results on September

| | Recall | Precision | Fires caught | False alarms |
|---|---|---|---|---|
| Random forest | 0.65 | 0.83 | 15 of 23 | 3 |
| Rule: no rain = fire | 0.91 | 0.75 | 21 of 23 | 7 |

## What I learned

**Cross-validation was too optimistic.** I aimed for 0.90 recall and got 0.65. The model missed 8 fires, all on days of 30 C or less with almost no rain. In the training months, only 16% of fire days were 31 C or cooler. In September it was 65%. The model had learned that fires happen on hot days, then met a month of cooler, dry fire days. The shuffled folds could not show this, since every fold came from the same summer months.

**Always compare against a simple rule.** If catching fires is the priority, the rain rule did better in September. With only 23 fires that is not a final verdict, but without the comparison I would not have known.

**I did not tune after seeing September.** Doing that would turn the test set into training data. A fair second attempt needs new data.

## Limitations

- 244 days, two regions, one summer
- Only 23 fires in the test month, so one missed fire moves recall by more than 4 points
- The model sees one day at a time and knows nothing about how dry the past week was
- This is a learning project, not a safety tool

## Next steps

- Add a `days_since_rain` feature and evaluate it on new data
- Warn the caller when the input is outside the range seen in training
- Run the tests automatically with GitHub Actions

## Project structure

```
app/         FastAPI app and request/response schemas
src/         data cleaning and model training
data/raw/    original dataset
models/      saved model (created by training)
notebooks/   data exploration
tests/       tests for cleaning, training and the API
Dockerfile
```

## Data source

Abid, F. (2019). *Algerian Forest Fires* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5KW4N

Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). I renamed the file and left the contents unchanged.
