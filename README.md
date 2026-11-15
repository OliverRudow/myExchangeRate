# myExchangeRate

A lightweight Python package to fetch and retrieve currency exchange rates from the [Frankfurter API](https://api.frankfurter.dev/).

## Features

- **Automated Data Fetching**: Retrieves current exchange rates directly upon initialization.
- **Robust Exception Handling**: Protects your application from hanging or crashing due to network issues, timeouts, or invalid server responses.
- **Easy Lookup**: Quick, case-insensitive rate retrieval using standard currency codes (e.g., `"USD"`).
- **Logging**: Uses Python's standard `logging` module instead of `print()` for flexible output control.

## Installation

```bash
pip install myExchangeRate
```

Or, from source:

```bash
poetry install
```

## Quick Start

```python
from myexchangerate import MyExchangeRate

# Initialize the client (automatically fetches the latest rates)
exchange = MyExchangeRate()

# Retrieve a specific exchange rate (case-insensitive)
usd_rate = exchange.get_exchange_rate("USD")

if usd_rate is not None:
    print(f"Current EUR/USD rate: {usd_rate}")
else:
    print("Rate not available — the API request may have failed.")
```

## Error Handling

The class uses Python's `logging` module to report problems.  If the remote API is unreachable, times out, or returns malformed data, an error is logged and the instance remains usable with an empty rate table — your application won't crash.

Caught exceptions:
- HTTP status errors (4xx, 5xx)
- Connection drops and DNS failures
- Request timeouts
- Malformed / non-JSON API payloads

## Configuration

Constants are defined in `myexchangerate/myExchangeRateDefinitions.py`:

| Constant | Default | Description |
|---|---|---|
| `STR_URL_2_EXCHANGE_DATA` | `https://api.frankfurter.dev/v2/rates` | API endpoint |
| `INT_RESPONSE_TIME_OUT` | `5` | Request timeout in seconds |

## Authors & License

- **Author**: Oliver Rudow
- **Version**: 0.1.0
- **Copyright**: Copyright 2026, Brain Center Höfen
