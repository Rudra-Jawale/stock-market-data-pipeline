import os
import json
import logging
from pathlib import Path
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

API_URL = "https://www.alphavantage.co/query"
RAW_DIR = Path("data/raw")

def fetch_stock_data(symbol: str) -> dict:

    api_key = os.getenv("ALPHA_VANTAGE_API_KEY")

    if not api_key:
        raise ValueError("Alpha Vantage API key is missing.")
    symbol = symbol.upper().strip()

    if not symbol:
        raise ValueError("Stock symbol cannot be empty.")

    params = {
        "fucntion" : "TIME_SERIES_DAILY",
        "symbol": symbol,
        "outputsie": "compact",
        "apikey": api_key
    }

    logger.info("Fetching stock data for %s",symbol)

    response = requests.get(
        API_URL,
        params = params,
        timeout = 30
    )

    response.raise_for_status()

    try:
        payload = response.json()
    except requests.exceptions.JSONecodeError as exc:
        raise ValueError("API returned invalid JSON.") from exc

    if "Error Message" in payload:
        raise ValueError(payload["Error Message"])

    if "Note" in payload or "Information" in payload:
        message = payload.get("Note") or payload.get("Information")
        raise RuntimeError(f"API limit or information:{message}")

    if "Time Series (Daily)" not in payload:
        raise ValueError(
            f"unexpected API responses: {payload}"
        )

    if not payload["Time Series (Daily)"]:
        raise ValueError("No stock records returned.")

    logger.info(
        "Successfuly fetched %s records for %s",
        len(payload["Time Series (Daily)"]),
        symbol
    )

    return payload

def save_raw_data(symbol:str, payload:dict)-> Path:
    RAW_DIR.mkdir(parents = True, exist_ok = True)

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%dT%H%M%SZ")

    file_path = RAW_DIR / f"{symbol}_{timestamp}.json"

    document = {
        "symbol":symbol,
        "source": "alpha_vantage",
        "fetched_at":datetime.now(
            timezone.utc
        ).isoformat(),
        "payload": payload
    }

    with open(file_path, "w", encoding = "utf-8") as file:
        json.dump(document, file, indent = 4)

    logger.info("Raw data saved to %s", file_path)

    return file_path