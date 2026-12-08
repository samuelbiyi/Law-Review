"""Nigeria consumer price index (World Bank FP.CPI.TOTL) for inflation-adjusting old fines."""
from common import DATA, http_get, save_json

URL = "https://api.worldbank.org/v2/country/NGA/indicator/FP.CPI.TOTL?format=json&per_page=200"
rows = http_get(URL).json()[1]
cpi = {r["date"]: r["value"] for r in rows if r["value"]}
save_json(DATA / "cpi.json", dict(sorted(cpi.items())))
print(len(cpi), "years of CPI")
