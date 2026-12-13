from decimal import Decimal, InvalidOperation

import pandas as pd

def transform_stock_data(payload: dict, symbol: str) -> pd.DataFrame:
    time_series = payload.get("Time Series (Daily)")

    if not time_series:
        raise ValueError("No daily stock data found in API responses.")

    records = []

    for trade_date, values in time_series.items():
        try:
            record = {
                "symbol": symbol.upper(),

                "trade_date": pd.to_datetime(
                    trade_date,
                    format = "%Y-%m-%d",
                    errors = "raise"
                ).date(),
                "open_price": Decimal(values["1. open"]),
                "high_price": Decimal(values["2. high"]),
                "low_price": Decimal(values["3. low"]),
                "close_price": Decimal(values["4. close"]),

                "volume": int(values["5. volume"])
            }
        

            prices = [
                record["open_price"],
                record["high_price"],
                record["low_price"],
                record["close_price"]
            ]

            if any(
                not price.is_finite() or price <=0
                for price in prices
            ):
                raise ValueError(
                    f"Incorrect price detected on {trade_date}"
                )

            if record["high_price"] < max(prices):
                raise ValueError(
                    f"Incorrect high price on {trade_date}"
                )

            if record["low_price"] > min(prices):
                raise ValueError(
                    f"Incorrect low price on {trade_date}"
                )

            if record["volume"] < 0:
                raise ValueError(
                    f"Negative volume on {trade_date}"
                )
            records.append(record)
        except (KeyError, ValueError, TypeError,
                        InvalidOperation) as exc:
                     
                     raise ValueError(
                         f"invalid stock record for {trade_date}:{exc}"
                     ) from exc

    df = pd.DataFrame(records)

    if df.duplicated(
        subset = ["symbol", "trade_date"]
    ).any():
        raise ValueError("Duplicate stock records detected.")


    df = df.sort_values(
        by = "trade_date"
    ).reset_index(drop = True)

    return df