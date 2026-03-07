import sys
import logging
from utils import string_to_operator


def setup_logging():
    formatter = logging.Formatter('%(levelname)s | %(name)s | %(asctime)s | %(lineno)d | %(message)s')

    root = logging.getLogger()
    if root.handlers:
        for handler in root.handlers[:]:
            root.removeHandler(handler)

    logging.basicConfig(
        stream=sys.stdout,
        level=logging.DEBUG,
        format='%(levelname)s | %(name)s | %(asctime)s | %(lineno)d | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def calc(args):
    logger = logging.getLogger('calculator')
    logger.info("Arguments: %s", args)

    num_1 = args[0]
    operator = args[1]
    num_2 = args[2]

    try:
        num_1 = float(num_1)
        logger.debug("Number 1 converted successfully: %s", num_1)
    except ValueError as e:
        logger.error("Error while converting number 1: %s", e)
        raise

    try:
        num_2 = float(num_2)
        logger.debug("Number 2 converted successfully: %s", num_2)
    except ValueError as e:
        logger.error("Error while converting number 2: %s", e)
        raise

    operator_func = string_to_operator(operator)
    logger.debug("Operator function resolved: %s", operator_func.__name__)

    result = operator_func(num_1, num_2)
    logger.info("Result: %s", result)

    message = f"{num_1} {operator} {num_2} = {result}"
    logger.info(message)
    print(message)


if __name__ == '__main__':
    setup_logging()
    # calc(sys.argv[1:])
    calc('2+3')
