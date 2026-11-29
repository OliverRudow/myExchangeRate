# myExchangeRate

`myExchangeRate` is a small Python client for retrieving currency exchange rates from the [Frankfurter API](https://api.frankfurter.dev/). It fetches rates once when a client is created and keeps them in memory for subsequent lookups.

## Features

- Fetches rates from the Frankfurter API during initialization.
- Looks up currencies by code without regard to letter case (for example, `"USD"` or `"usd"`).
- Uses Python's standard `logging` module to report request and response errors.
- Applies a five-second request timeout by default.

## Requirements

- Python 3.10 or newer (as specified in `pyproject.toml`).
- Network access to the Frankfurter API when creating a client.

## Installation

From the project directory, install the package and its dependencies with pip:

```bash
python -m pip install .
```

Alternatively, install the project dependencies with Poetry:

```bash
poetry install
```

## Quick start

```python
from myexchangerate import MyExchangeRate

# Fetch and cache the latest available rates.
exchange = MyExchangeRate()

# Rates are quoted against EUR by the configured Frankfurter endpoint.
usd_rate = exchange.get_exchange_rate("USD")

if usd_rate is not None:
    print(f"EUR/USD: {usd_rate}")
else:
    print("The USD rate is unavailable.")
```

`get_exchange_rate(currency_code)` returns a `float` when the currency is present in the cached response, or `None` when it is unavailable. The lookup is case-insensitive. Creating another `MyExchangeRate` instance performs a new request; lookups on an existing instance use its cached data.

## Logging and errors

Request failures, non-success HTTP responses, and JSON parsing errors are reported through the `myexchangerate` logger. To display these messages in a script, configure logging, for example:

```python
import logging

logging.basicConfig(level=logging.INFO)
```

If the request fails or the JSON response is invalid, the client logs the problem and keeps an empty rate cache. An unexpected top-level response format is logged as a warning. With an empty cache, lookups return `None`. The request timeout and API endpoint are configured in `myexchangerate/myExchangeRateDefinitions.py`:

| Constant | Default | Description |
|---|---|---|
| `STR_URL_2_EXCHANGE_DATA` | `https://api.frankfurter.dev/v2/rates` | Frankfurter API endpoint |
| `INT_RESPONSE_TIME_OUT` | `5` | Request timeout in seconds |

## Project information

- **Version:** 1.0.0
- **Author:** Oliver Rudow
