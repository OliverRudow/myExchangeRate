"""Demo script that shows how to use the myExchangeRate package."""

import logging

from myexchangerate import MyExchangeRate

logging.basicConfig(level=logging.INFO)


def main() -> None:
    exchange = MyExchangeRate()

    for currency in ("USD", "GBP", "JPY", "ZAR"):
        rate = exchange.get_exchange_rate(currency)
        if rate is not None:
            print(f"EUR/{currency}: {rate}")
        else:
            print(f"Rate for {currency} not available.")


if __name__ == "__main__":
    main()
