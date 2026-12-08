"""Client and input validation for the voltage forecasting competition."""

import math
import random
from collections.abc import Iterable, Mapping
from numbers import Integral, Real
from urllib.parse import urlsplit

import requests

SUBSTATIONS = ("S_001", "S_002", "S_003")
GROUPS = SUBSTATIONS
QUANTILES = ("q1", "q10", "q50", "q90", "q99")
POINTS_PER_SERIES = 48


def format_forecast(forecast):
    """Validate a forecast by substation and return JSON-ready numbers.

    Series can be lists, NumPy arrays, pandas Series, or other iterables.
    """
    if not isinstance(forecast, Mapping) or set(forecast) != set(SUBSTATIONS):
        raise ValueError(
            f"Forecast must contain exactly the substations {SUBSTATIONS}."
        )

    result = {}
    for group in SUBSTATIONS:
        group_data = forecast[group]
        if not isinstance(group_data, Mapping) or set(group_data) != set(QUANTILES):
            raise ValueError(f"{group} must contain exactly the quantiles {QUANTILES}.")
        result[group] = {}
        for quantile in QUANTILES:
            series = group_data[quantile]
            if isinstance(series, (str, bytes, Mapping)) or not isinstance(
                series, Iterable
            ):
                # Preserve the validation API's ValueError contract.
                raise ValueError(f"{group}.{quantile} must be a sequence of numbers.")  # noqa: TRY004
            values = list(series)
            if len(values) != POINTS_PER_SERIES:
                raise ValueError(
                    f"{group}.{quantile} must contain exactly {POINTS_PER_SERIES} values."
                )
            converted = []
            for value in values:
                if isinstance(value, bool) or not isinstance(value, Real):
                    raise ValueError(  # noqa: TRY004
                        f"{group}.{quantile} must contain only finite numbers."
                    )
                try:
                    finite = math.isfinite(value)
                except OverflowError as error:
                    raise ValueError(
                        f"{group}.{quantile} contains a number too large to represent."
                    ) from error
                if not finite:
                    raise ValueError(
                        f"{group}.{quantile} must contain only finite numbers."
                    )
                converted.append(
                    int(value) if isinstance(value, Integral) else float(value)
                )
            result[group][quantile] = converted
    return result


def example_forecast():
    """Build a synthetic example; replace its values with a real forecast."""
    return {
        group: {quantile: [1.0] * POINTS_PER_SERIES for quantile in QUANTILES}
        for group in SUBSTATIONS
    }


def simulate_forecast_payload(seed=2026):
    """Create a deterministic, valid demo payload without using real observations.

    The values show a simple intraday pattern with fixed, quantile-ordered
    uncertainty bands. Replace this with model output before a real submission.
    """
    rng = random.Random(seed)
    forecast = {}

    for group_index, group in enumerate(SUBSTATIONS):
        median = []
        for period in range(POINTS_PER_SERIES):
            intraday = 8.0 * math.sin((period / POINTS_PER_SERIES) * 2 * math.pi)
            noise = rng.gauss(0.0, 1.5)
            median.append(230.0 + group_index * 10.0 + intraday + noise)

        forecast[group] = {
            "q1": [value - 12.0 for value in median],
            "q10": [value - 6.0 for value in median],
            "q50": median,
            "q90": [value + 6.0 for value in median],
            "q99": [value + 12.0 for value in median],
        }

    return format_forecast(forecast)


class CompetitionAPI:
    """Access the competition API with one participant's Bearer token."""

    def __init__(self, base_url, token):
        url = urlsplit(base_url)
        if (
            url.scheme not in ("http", "https")
            or not url.netloc
            or url.username
            or url.password
            or url.query
            or url.fragment
        ):
            raise ValueError(
                "Provide the competition site URL without credentials, query, or fragment."
            )
        if not isinstance(token, str) or not token.strip():
            raise ValueError("Provide your individual competition API token.")
        self.base_url = base_url.rstrip("/")
        self._token = token.strip()
        self.session = requests.Session()

    def _request(self, method, path, *, payload=None):
        response = self.session.request(
            method,
            f"{self.base_url}{path}",
            headers={"Authorization": f"Bearer {self._token}"},
            json=payload,
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    def submit(self, forecast):
        """Submit a forecast; this replaces your previous submission for today."""
        return self._request(
            "POST", "/api/submissions/", payload=format_forecast(forecast)
        )

    def current(self):
        """Return your latest submission, including its forecast and score."""
        return self._request("GET", "/api/submissions/current/")

    def leaderboard(self):
        """Return all leaderboard scores and only your own forecast data."""
        return self._request("GET", "/api/leaderboard/")


ForecastAPI = CompetitionAPI
