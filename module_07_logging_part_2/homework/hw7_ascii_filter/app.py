import logging.config
from utils import string_to_operator

LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {
        "ascii_only": {
            "()": "filters.AsciiFilter"
        }
    },
    "formatters": {
        "simple": {
            "()": "logging.Formatter",
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "level": "DEBUG",
            "formatter": "simple",
            "filters": ["ascii_only"]
        }
    },
    "root": {
        "level": "DEBUG",
        "handlers": ["console"]
    }
}

logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)

def calc(args):
    logger.debug("Arguments: %s", args)

    num_1 = args[0]
    operator = args[1]
    num_2 = args[2]

    try:
        num_1 = float(num_1)
        logger.debug("Number 1 converted: %s", num_1)
    except ValueError as e:
        logger.error("Error while converting number 1: %s", e)
        return

    try:
        num_2 = float(num_2)
        logger.debug("Number 2 converted: %s", num_2)
    except ValueError as e:
        logger.error("Error while converting number 2: %s", e)
        return

    try:
        operator_func = string_to_operator(operator)
        result = operator_func(num_1, num_2)
        logger.info("Result: %s", result)
        logger.info("%s %s %s = %s", num_1, operator, num_2, result)
    except ValueError as e:
        logger.error("Operator error: %s", e)

if __name__ == '__main__':
    calc(['2', '+', '3'])
