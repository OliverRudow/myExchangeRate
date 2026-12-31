"""Fetch and query cached currency exchange rates from the Frankfurter API."""

import logging
from math import isfinite

import requests
from requests.exceptions import ConnectionError, HTTPError, RequestException, Timeout

from myexchangerate import myExchangeRateDefinitions

logger = logging.getLogger(__name__)


class MyExchangeRate:
    """Fetches current currency exchange rates from the Frankfurter API.

    On initialization the class performs a single HTTP GET request and caches
    the returned rates.  Subsequent calls to :meth:`get_exchange_rate` work
    entirely offline against the cached data.
    """

    _url: str
    _timeout: int
    _rates: dict[str, float]

    def __init__(self) -> None:
        """Fetch rates once and keep valid entries in a normalized cache."""
        self._url = myExchangeRateDefinitions.STR_URL_2_EXCHANGE_DATA
        self._timeout = myExchangeRateDefinitions.INT_RESPONSE_TIME_OUT
        self._rates = {}

        try:
            response = requests.get(self._url, timeout=self._timeout)
            response.raise_for_status()

        except HTTPError as exc:
            logger.error("HTTP error while fetching exchange rates: %s", exc)
        except ConnectionError as exc:
            logger.error("Network/connection error: %s", exc)
        except Timeout as exc:
            logger.error("Request timed out: %s", exc)
        except RequestException as exc:
            logger.error("Request failed: %s", exc)
        except Exception as exc:  # noqa: BLE001
            logger.error("Unexpected error while fetching exchange rates: %s", exc)
        else:
            try:
                data = response.json()
                # Frankfurter v2 returns a list of {"quote": "...", "rate": ...}.
                if isinstance(data, list):
                    for item in data:
                        if not isinstance(item, dict):
                            logger.warning("Skipping malformed exchange-rate entry.")
                            continue

                        quote = item.get("quote")
                        rate = item.get("rate")
                        if (
                            not isinstance(quote, str)
                            or not quote.strip()
                            or isinstance(rate, bool)
                            or not isinstance(rate, (int, float))
                        ):
                            logger.warning("Skipping malformed exchange-rate entry.")
                            continue

                        try:
                            rate = float(rate)
                        except OverflowError:
                            logger.warning("Skipping malformed exchange-rate entry.")
                            continue

                        if not isfinite(rate) or rate <= 0:
                            logger.warning("Skipping malformed exchange-rate entry.")
                            continue

                        self._rates[quote.strip().upper()] = rate
                else:
                    logger.warning("Unexpected API response format (expected list).")
            except ValueError as exc:
                logger.error("Failed to parse JSON response: %s", exc)

    def get_exchange_rate(self, currency_code: str) -> float | None:
        """Return the exchange rate for *currency_code*, or ``None`` if unavailable.

        The lookup is case-insensitive.
        """
        if not isinstance(currency_code, str):
            return None

        code = currency_code.strip().upper()
        if not code:
            return None

        return self._rates.get(code)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    exchange = MyExchangeRate()
    print(exchange.get_exchange_rate("ZAR"))










