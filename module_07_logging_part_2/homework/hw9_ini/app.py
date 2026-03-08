import sys
import logging.config
from utils import string_to_operator

LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'fileFormatter': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            'datefmt': '%Y-%m-%dT%H:%M:%S%Z',
        },
        'consoleFormatter': {
            'format': '%(levelname)s - %(message)s',
            'datefmt': '%Y-%m-%dT%H:%M:%S%Z',
        },
    },
    'handlers': {
        'consoleHandler': {
            'class': 'logging.StreamHandler',
            'level': 'WARNING',
            'formatter': 'consoleFormatter',
            'stream': sys.stdout,
        },
        'fileHandler': {
            'class': 'logging.FileHandler',
            'level': 'DEBUG',
            'formatter': 'fileFormatter',
            'filename': 'logfile.log',
        },
    },
    'loggers': {
        'appLogger': {
            'level': 'DEBUG',
            'handlers': ['consoleHandler', 'fileHandler'],
            'qualname': 'appLogger',
            'propagate': 0,
        },
    },
    'root': {
        'level': 'DEBUG',
        'handlers': ['consoleHandler'],
    },
}

logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger('appLogger')

def calc(args):
    print("Arguments: ", args)

    num_1 = args[0]
    operator = args[1]
    num_2 = args[2]

    try:
        num_1 = float(num_1)
    except ValueError as e:
        print("Error while converting number 1")
        print(e)

    try:
        num_2 = float(num_2)
    except ValueError as e:
        print("Error while converting number 2")
        print(e)

    operator_func = string_to_operator(operator)

    result = operator_func(num_1, num_2)

    print("Result: ", result)
    print(f"{num_1} {operator} {num_2} = {result}")


if __name__ == '__main__':
    # calc(sys.argv[1:])
    calc(['2', '+', '3'])
