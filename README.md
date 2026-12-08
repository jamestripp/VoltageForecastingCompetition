# Supergen Energy Networks: Voltage Forecasting Competition

This repository contains some basic utilities and an example to help teams get started with the Supergen Energy Networks Voltage Forecasting Competition. Full details of the competition can be found [here]().

## Downloading data

You can download data via the [UK Power Networks Open Data Portal](https://ukpowernetworks.opendatasoft.com/pages/home/). You will need to create an account on the UK Power Networks, log in, click on your profile in the top right, then API keys and click Generate a new API key and create an API key.

Place that API key in a file called .env containing your API key as a variable called UKPN-API_KEY.

```
UKPN_API_KEY=your_actual_api_key_here
```

UKPN provide a Python package for downloading data called [UKPyN](https://pypi.org/project/ukpyn/). Instructions for installing the package are [here](https://github.com/UKPN-DSO/ukpyn). One method is using a utility called uv and the instructions are below, where we install uv, create a virtual environment, then install ukpyn within that virtual environment.

```
pip3 install uv
uv venv
source .venv/bin/activate
uv pip install ukpyn
```

There are several examples showing how to use the UKPyN portal to download data [here](https://ukpn-dso.github.io/ukpyn/tutorials/#before-running-notebooks) and you can find a basic example to verify your API key works in the verify_ukpyn_access.py file in this repository.

## Submitting data

You can submit data to the University of Birmingham website via an API.

In `.env`, set:

- `COMPETITION_URL` to the HTTPS address supplied by the organisers.
- `COMPETITION_API_TOKEN` to your own key from the site's **My API token**
  page.

With the virtual environment activated, install the submission client
dependencies with `uv pip install requests python-dotenv`.
To run the example notebook, you will also need Jupyter.

Each forecast is a JSON object with exactly three substations: `S_001`,
`S_002`, and `S_003`. Each substation has exactly five quantile arrays,
`q1`, `q10`, `q50`, `q90`, and `q99`.
Each array contains **48 finite numbers**, in half-hourly time order. Strings,
booleans, NaN, infinity, missing or extra keys and the old 24-value format are
not accepted. The former `A`–`E` keys are not accepted; create a new forecast
for the three substations rather than assuming a mapping from the old groups.

[sample_submission.ipynb](sample_submission.ipynb) generates synthetic data,
submits it, and shows how to retrieve the current submission and leaderboard.
Running its submission cell sends a real submission and may replace today's
entry. The sample values are not real forecasts.

The following example loads your own `submission.json`, checks its structure
with `format_forecast`, submits it using `CompetitionAPI.submit`, and prints
the receipt. Run it from the repository directory after configuring `.env`.
`submission.json` is ignored by Git and must be created locally.

```python
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from comp_utils import CompetitionAPI, format_forecast

load_dotenv(".env")
with Path("submission.json").open(encoding="utf-8") as file:
    payload = format_forecast(json.load(file))

api = CompetitionAPI(os.environ["COMPETITION_URL"], os.environ["COMPETITION_API_TOKEN"])
receipt = api.submit(payload)  # Submits immediately and can replace today's entry.
print(json.dumps(receipt, indent=2))
```

`submit` also validates the forecast itself. To inspect your latest submission
or the leaderboard instead, call `api.current()` or `api.leaderboard()`,
respectively; these do not submit a forecast. The previous `ForecastAPI` name
remains available as an alias for `CompetitionAPI`.

The client uses a Bearer token, a 30-second timeout, and raises an HTTP error
for unsuccessful responses. It does not automatically retry a submission.

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/api/submissions/` | Submit your forecast; `201` means a new daily entry and `200` means a replacement. |
| GET | `/api/submissions/current/` | Return your latest submission, including `id`, `submitted_at`, `score` and `result`; `404` means you have none. |
| GET | `/api/leaderboard/` | Return `generated_at`, `scoring_period`, `overall_leaderboard`, `individual_leaderboard` and `days`. |

### Downloading your current submission and the leaderboard

`api.current()` fetches your latest submission only; it is not a submission
history endpoint. Its response includes the submission ID, submission time,
score and `result` forecast. If you have not submitted, the API returns `404`,
which the client raises as `requests.HTTPError`.

`api.leaderboard()` fetches the complete leaderboard response as JSON:

- `generated_at` and `scoring_period` describe when the leaderboard was
  generated and the period being scored.
- `overall_leaderboard` and `individual_leaderboard` contain the overall and
  individual rankings.
- `days` contains daily records, including scored group summaries and a flat
  list of submissions. The daily submission list can include entries that are
  still pending.

The leaderboard includes participants' names, groups and scores, but a
submission's `result` forecast is included only for the participant whose
token was used. A participant who changes groups retains their historical
group in daily records, while overall rankings use current membership. If a
historical group has no current members, its entries may not appear in the
overall groups' submission lists; check `days` for the daily records. Website
filters do not filter the API response.

The following example saves both responses as JSON files in the current
directory. It saves the leaderboard even when your account has no current
submission.

```python
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from comp_utils import CompetitionAPI

load_dotenv(".env")
api = CompetitionAPI(
    os.environ["COMPETITION_URL"],
    os.environ["COMPETITION_API_TOKEN"],
)

leaderboard = api.leaderboard()
Path("leaderboard.json").write_text(json.dumps(leaderboard, indent=2), encoding="utf-8")

try:
    current_submission = api.current()
except requests.HTTPError as error:
    if error.response is None or error.response.status_code != 404:
        raise
    print("No current submission was found.")
else:
    Path("current_submission.json").write_text(
        json.dumps(current_submission, indent=2), encoding="utf-8"
    )
```

Run this from the repository directory after setting `COMPETITION_URL` and
`COMPETITION_API_TOKEN` in `.env`. These GET requests only retrieve data; they
do not submit or replace a forecast.

Common API errors: `400` invalid JSON or forecast shape; `401` missing or invalid
token; `403` suspended access or outside the configured competition dates;
`409` a newer submission was already received; `415` wrong content type; and
`503` submissions are closed (the response includes `next_opening_at`).
Check the response body and contact the organisers if needed.

## Development checks

GitHub Actions runs lint and formatting checks, plus Python syntax and notebook
schema validation on Python 3.10–3.14, for pushes and pull requests. These
checks do not execute the scripts or notebook, so CI does not need credentials,
access the data portal or submit forecasts. Python syntax and notebook schema
checks cover all non-ignored repository files of those types.

To run the checks locally, activate the virtual environment from the setup
above and install the check dependencies:

```sh
uv pip install "nbformat>=5,<6" ruff==0.17.1
ruff check .
ruff format --check .
git ls-files -z --cached --others --exclude-standard -- '*.py' | xargs -0 python -m py_compile
git ls-files -z --cached --others --exclude-standard -- '*.ipynb' | xargs -0 -n 1 python -c 'import sys, nbformat; nbformat.validate(nbformat.read(sys.argv[1], as_version=nbformat.NO_CONVERT))'
```
