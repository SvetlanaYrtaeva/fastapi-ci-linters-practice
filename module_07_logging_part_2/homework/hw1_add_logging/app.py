import logging
from utils import string_to_operator

logger = logging.getLogger('app')
logger.setLevel(logging.DEBUG)

handler = logging.StreamHandler()
handler.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)


def calc(args):
    logger.info(f"Arguments: {args}")

    num_1 = args[0]
    operator = args[1]
    num_2 = args[2]

    try:
        num_1 = float(num_1)
    except ValueError as e:
        logger.error(f"Error while converting number 1: {e}")
        return

    try:
        num_2 = float(num_2)
    except ValueError as e:
        logger.error(f"Error while converting number 2: {e}")
        return

    try:
        operator_func = string_to_operator(operator)
        result = operator_func(num_1, num_2)
        logger.info(f"Result: {result}")
        logger.info(f"{num_1} {operator} {num_2} = {result}")
    except ValueError as e:
        logger.error(f"Operator error: {e}")


if __name__ == '__main__':
    # calc(sys.argv[1:])
    calc('2+3')
