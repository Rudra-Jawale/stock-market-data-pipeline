import logging
from src.extract import(
    fetch_stock_data,
    save_raw_data
)

from src.transform import(
    transform_stock_data
)

from src.load import(
    get_engine,
    load_raw,
    load_prices
)

logging.basicConfig(
    level = logging.INFO,
    format = "%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

def run_pipeline(symbol:str = "IBM"):
    symbol = symbol.upper().strip()

    logger.info(
        "Starting stock market pipeline for %s",
        symbol
    )

    engine = None

    try:
        logger.info("Starting extraction")

        payload = fetch_stock_data(symbol)

        logger.info("Saving raw API responses")

        raw_path = save_raw_data(
            symbol,
            payload
        )

        logger.info("Raw data saved: %s", raw_path)

        logger.info("Starting transformation")

        df = transform_stock_data(
            payload,
            symbol
        )

        logger.info(
            "Transformation completed. Records: %s",
            len(df)
        )

        logger.info("Connecting to PostgresSQL")

        engine = get_engine()

        logger.info("Loading raw API reponses")

        load_raw(
            engine,
            symbol,
            payload
        )

        logger.info("Loading tranformed stock data")

        load_prices(
            engine,
            df
        )

        logger.info(
            "Pipeline completed successfuly for %s",
            symbol
        )

        return len(df)

    except Exception:
        logger.exception(
            "Pipeline failed for %s",
            symbol
        )

        raise

    finally:
        if engine is not None:
            engine.dispose()

if __name__ == "__main__":

    run_pipeline("IBM")