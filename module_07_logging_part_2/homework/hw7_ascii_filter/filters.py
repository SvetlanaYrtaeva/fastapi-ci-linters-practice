import logging

class AsciiFilter(logging.Filter):
    def filter(self, record):
        msg = str(record.getMessage())
        return msg.isascii()
