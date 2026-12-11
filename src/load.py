import os
import json

from dotenv import load_dotenv 
from sqlalchemy import create_engine, text
from sqlalchemy import URL

load_dotenv()

def get_engine():
    required_variables = [
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD"
    ]

    missing = [
        variable for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing:
        raise ValueError(
            f"Missing databse setting: {missing}"
        )

    database_url = URL.create(
        drivername = "postgressql+psycopg2",
        username = os.environ["DB_USER"],
        password = os.environ["DB_PASSWORD"],

        host = os.environ["DB_HOST"],
        port = int(os.environ["DB_PORT"]),
        database = os.environ["DB_NAME"]
    )

    engine = create_engine(
        database_url,
        pool_pre_ping = True
    )

    return engine

def load_raw(engine, symbol: str, payload:dict):
    query = text()

    with engine.begin() as connection:
        connection.execute(
            query,
            {
                "symbol":symbol.upper(),
                "source": "alpha_vantage",
                "payload": json.dumps(payload)
            }
        )

    print("Raw API response loaded successfuly.")

def load_prices(engine, df):
    if df.empty:
        raise ValueError("Cannot load an empty DataFrame.")

    query = text()
    records = df.to_dict(orient = "records")
    with engine.begin() as connection:
        connection.execute(
            query,
            records
        )

    print(
        f"{len(records)} stock records loaded successfuly."
    )