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
