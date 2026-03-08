import logging
import sys
from pathlib import Path


class LevelFileHandler(logging.Handler):

    def __init__(self, base_dir='logs'):
        super().__init__()
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(exist_ok=True)

        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.setFormatter(formatter)

    def emit(self, record):
        level_name = record.levelname.lower()

        file_mapping = {
            'debug': 'calc_debug.log',
            'info': 'calc_info.log',
            'warning': 'calc_warning.log',
            'error': 'calc_error.log',
            'critical': 'calc_critical.log'
        }

        filename = file_mapping.get(level_name, 'calc_default.log')
        filepath = self.base_dir / filename

        try:
            file_handler = logging.FileHandler(filepath, mode='a', encoding='utf-8')
            file_handler.setFormatter(self.formatter)
            file_handler.emit(record)
            file_handler.close()
        except Exception:
            self.handleError(record)


def get_logger(name):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    level_handler = LevelFileHandler()
    logger.addHandler(level_handler)

    console_handler = logging.StreamHandler(sys.stdout)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    return logger
