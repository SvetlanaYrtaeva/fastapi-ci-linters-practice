import logging.config
from utils import string_to_operator

LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
        },
    },
    'handlers': {
        'default': {
            'level': 'INFO',
            'formatter': 'standard',
            'class': 'logging.StreamHandler',
        },
        'http': {
            'level': 'INFO',
            'formatter': 'standard',
            'class': 'logging.handlers.HTTPHandler',
            'host': 'localhost:5000',
            'url': '/log',
            'method': 'POST',
        }
    },
    'root': {
        'handlers': ['default', 'http'],
        'level': 'INFO',
    },
}

logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)

def calc(args):
    logger.info(f"Arguments: {args}")

    num_1 = args[0]
    operator = args[1]
    num_2 = args[2]

    try:
        num_1 = float(num_1)
        logger.debug(f"num_1 converted to float: {num_1}")
    except ValueError as e:
        logger.error(f"Error while converting number 1: {e}")
        return

    try:
        num_2 = float(num_2)
        logger.debug(f"num_2 converted to float: {num_2}")
    except ValueError as e:
        logger.error(f"Error while converting number 2: {e}")
        return

    try:
        operator_func = string_to_operator(operator)
        result = operator_func(num_1, num_2)
        logger.info(f"Result: {result}")
        print(f"{num_1} {operator} {num_2} = {result}")
    except ValueError as e:
        logger.error(f"Operator error: {e}")

if __name__ == '__main__':
    # calc(sys.argv[1:])
    calc('2+3')
