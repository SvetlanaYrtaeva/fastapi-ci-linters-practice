import logging
from logging.handlers import TimedRotatingFileHandler
from typing import Union, Callable
from operator import sub, mul, truediv, add

logger = logging.getLogger('utils')
logger.setLevel(logging.INFO)
logger.handlers.clear()

handler = TimedRotatingFileHandler(
    'utils.log',
    when='H',
    interval=10,
    backupCount=3,
    encoding='utf-8',
    delay=False
)

formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.propagate = False

OPERATORS = {
    '+': add,
    '-': sub,
    '*': mul,
    '/': truediv,
}

Numeric = Union[int, float]


def string_to_operator(value: str) -> Callable[[Numeric, Numeric], Numeric]:
    logger.info(f"=== START: Processing operator '{value}' ===")

    if not isinstance(value, str):
        logger.error(f"Wrong operator type: {value} (expected str)")
        raise ValueError("wrong operator type")

    if value not in OPERATORS:
        logger.error(f"Wrong operator value: {value}")
        raise ValueError("wrong operator value")

    logger.info(f"Operator '{value}' mapped successfully")
    logger.info("=== END ===")
    return OPERATORS[value]
