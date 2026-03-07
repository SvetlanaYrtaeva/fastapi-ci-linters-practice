import logging.config
from utils import string_to_operator
from logging_config import dict_config  # Импорт конфигурации

logging.config.dictConfig(dict_config)

logger = logging.getLogger('calc_app')


def calc(args):
    logger.info(f"Arguments: {args}")

    num_1 = args[0]
    operator = args[1]
    num_2 = args[2]

    try:
        num_1 = float(num_1)
        logger.debug(f"Converted num_1 to float: {num_1}")
    except ValueError as e:
        logger.error("Error while converting number 1")
        logger.exception(e)
        return

    try:
        num_2 = float(num_2)
        logger.debug(f"Converted num_2 to float: {num_2}")
    except ValueError as e:
        logger.error("Error while converting number 2")
        logger.exception(e)
        return

    try:
        operator_func = string_to_operator(operator)
        logger.debug(f"Operator function: {operator_func.__name__}")
    except ValueError as e:
        logger.error(f"Invalid operator: {operator}")
        logger.exception(e)
        return

    result = operator_func(num_1, num_2)

    logger.info(f"Result: {result}")
    print(f"{num_1} {operator} {num_2} = {result}")
    logger.debug(f"Calculation completed successfully: {num_1} {operator} {num_2} = {result}")


if __name__ == '__main__':
    # calc(sys.argv[1:])
    calc('2+3')
