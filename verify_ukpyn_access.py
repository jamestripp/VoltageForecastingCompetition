import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

if not os.getenv("UKPN_API_KEY"):
    raise RuntimeError("UKPN_API_KEY was not loaded")

from ukpyn import ltds

table_3a = ltds.get_table_3a(licence_area="EPN")
print(table_3a.total_count)
