"""myExchangeRate – fetch and query currency exchange rates from the Frankfurter API."""

import logging
from dataclasses import dataclass, field

import requests
from requests.exceptions import ConnectionError, HTTPError, RequestException, Timeout

from myexchangerate import myExchangeRateDefinitions

logger = logging.getLogger(__name__)


@dataclass(init=False)
class MyExchangeRate:
    """Fetches current currency exchange rates from the Frankfurter API.

    On initialization the class performs a single HTTP GET request and caches
    the returned rates.  Subsequent calls to :meth:`get_exchange_rate` work
    entirely offline against the cached data.
    """

    _url: str = field(init=False)
    _timeout: int = field(init=False)
    _rates: dict[str, float] = field(init=False, default_factory=dict)

    def __init__(self) -> None:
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
                # The v2 API returns a list of {"quote": "...", "rate": ...} items
                if isinstance(data, list):
                    self._rates = {item["quote"]: item["rate"] for item in data}
                else:
                    logger.warning("Unexpected API response format (expected list).")
            except (ValueError, KeyError) as exc:
                logger.error("Failed to parse JSON response: %s", exc)

    def get_exchange_rate(self, currency_code: str) -> float | None:
        """Return the exchange rate for *currency_code*, or ``None`` if unavailable.

        The lookup is case-insensitive.
        """
        if not currency_code:
            return None

        code = currency_code.upper()
        return self._rates.get(code)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    exchange = MyExchangeRate()
    print(exchange.get_exchange_rate("ZAR"))










