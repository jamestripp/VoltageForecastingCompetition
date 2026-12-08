# Voltage Forecasting Competition

## Setup

Create a virtual environment and install the dependencies:

```sh
pip3 install uv
uv venv
source .venv/bin/activate
uv pip install ukpyn python-dotenv requests jupyter
```

Create a `.env` file in the repository directory:

```text
UKPN_API_KEY=your_ukpn_api_key
COMPETITION_URL=https://your-competition-site
COMPETITION_API_TOKEN=your_competition_api_token
```

Get a UKPN key from the [Open Data Portal](https://ukpowernetworks.opendatasoft.com/pages/home/)
and your competition URL and token from the organisers. Run
`python verify_ukpyn_access.py` to check your UKPN access. See the
[UKPyN tutorials](https://ukpn-dso.github.io/ukpyn/tutorials/) for downloading data.

## Submit a forecast

Each forecast must contain exactly three substations: `S_001`, `S_002` and
`S_003`. Each must contain `q1`, `q10`, `q50`, `q90` and `q99`, with
48 finite numbers per quantile in half-hourly order.

Open [sample_submission.ipynb](sample_submission.ipynb) for a synthetic example
and the current-submission and leaderboard API calls. **Running its submission
cell submits data and may replace today's entry.**

To submit your own forecast, save it as `submission.json` in the repository
directory and run `python submit_data.py`. This file is ignored by Git.

The `CompetitionAPI` client provides `submit(forecast)`, `current()` and
`leaderboard()`. It raises HTTP errors and does not retry submissions.

## Checks

GitHub Actions runs lint, formatting, Python syntax and notebook schema checks.
