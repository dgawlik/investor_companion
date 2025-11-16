
import logging


def today_date() -> str:
    """Returns today's date in YYYY-MM-DD format."""
    from datetime import datetime

    logging.info("Getting today's date.")
    return datetime.now().strftime("%Y-%m-%d")