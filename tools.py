"""Live data tools: structured, time-stamped data; the answer layer only phrases it.
Prices/weather are NEVER stored in the vector index.
Mock data below is DEMO ONLY: implement the same .get() against Agmarknet (data.gov.in) / IMD / a weather API."""
from datetime import date

class MockMandiTool:
    source = "Agmarknet (demo data)"
    DATA = {("cotton", "Nagpur"): 7100, ("onion", "Lasalgaon"): 1850, ("wheat", "Pune"): 2400,
            ("tomato", "Pune"): 1600, ("soybean", "Nagpur"): 4300}
    def get(self, crop, market=None):
        for (c, m), p in self.DATA.items():
            if c == crop and (market is None or m == market):
                return {"crop": crop, "market": m, "modal_price": p, "unit": "Rs/quintal",
                        "as_of": date.today().isoformat(), "source": self.source}
        return None

class MockWeatherTool:
    source = "IMD agromet advisory (demo data)"
    def get(self, state=None):
        if not state:
            return None
        return {"state": state, "summary": "partly cloudy, light rain possible",
                "as_of": date.today().isoformat(), "source": self.source}
