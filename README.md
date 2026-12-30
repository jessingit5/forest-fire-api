# Forest Fire Predictor

Send today's weather, get back fire or no fire. Raw CSV to a Docker container.

```
raw CSV -> clean.py -> train.py -> model.joblib -> FastAPI -> Docker
```

You write the code in every file marked `TODO`. The tests tell you when each milestone is done.

## Setup (Python 3.11 or newer)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest                           # everything fails. That is the starting point.
```

## The data

Algerian Forest Fires: 244 days from June to September 2012, in two regions (Bejaia and Sidi Bel-abbes). 138 fire, 106 not fire.
Source: Abid (2019), UCI Machine Learning Repository, https://doi.org/10.24432/C5KW4N

| Group | Columns |
|---|---|
| Weather | temperature (C), rh (humidity %), ws (wind km/h), rain (mm) |
| Fire weather index codes | ffmc, dmc, dc, isi, bui, fwi |

## The trap: why we only use weather

Many tutorials use every column and report about 97% accuracy. But this single line, with no ML at all, also gets 97% on the full dataset:

```python
fire = ffmc >= 80
```

FFMC is already a fire danger score, calculated from weather. A model that uses it is mostly copying another formula's answer. Predicting from raw weather is harder, and it is the more honest problem. It also makes a better API, since anyone can look up temperature, humidity, wind and rain.

Check the claim yourself once Milestone 1 works.

## Milestones

### 1. Clean the data: `src/clean.py`
Open the CSV in a text editor first. Look for:
- Two tables stacked in one file, each with its own title and header row
- Extra spaces in column names and labels
- One row where a comma is missing, so two numbers share a cell. Repair it, do not drop it.

**Done when:** `pytest tests/test_1_clean.py` passes.

### 2. Split and compare models: `src/train.py`
- Train on June to August, test on September. In real life you predict the future from the past, and a random split would put neighboring days on both sides.
- On the training data, compare a dummy, logistic regression and one tree model with 5 fold cross validation. Use `StratifiedKFold(5, shuffle=True, random_state=42)` and `scoring="average_precision"`.

**Done when:** you can say which model you picked and why.

### 3. Pick the cutoff and save: `src/train.py`
- A missed fire is worse than a false alarm, so aim for recall of at least 0.90 on the training folds.
- Look at September **once**, then save the model, cutoff and feature names together.
- Your September recall will probably land well below 0.90. That is not a bug. Compare the fire rate in June to August with September, then write 2 or 3 sentences on what else could be going on.

**Done when:** `python -m src.train` runs and `pytest tests/test_2_train.py` passes.

### 4. Serve it: `app/schemas.py` and `app/main.py`
- `GET /health` and `POST /predict`
- Load the model once at startup
- Reject impossible weather with a 422

**Done when:** `pytest tests/test_3_api.py` passes and `/docs` works in your browser.

### 5. Containerize it: `Dockerfile`

```bash
docker build -t fire-api .
docker run --rm -p 8000:8000 fire-api
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"temperature": 38, "rh": 30, "ws": 15, "rain": 0}'
```

**Done when:** the curl returns a prediction and the container does not run as root.

### 6. Stretch goals
- The model only sees today. A forest also remembers the last dry week. Add `days_since_rain` per region and see if September recall improves. What changes in the API if you ship it?
- Warn the caller when the input is outside the range seen in training.
- Run the tests in GitHub Actions.

## Be honest about it
- 244 days, two regions, one summer. This is a learning project, not a safety tool.
- September has only 23 fire days, so one missed fire moves recall by more than 4 points.
