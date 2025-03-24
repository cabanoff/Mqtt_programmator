import logging.config
import sys
from colorama import Fore, Style

class ColoredFormatter(logging.Formatter):

    COLORS = {
        'DEBUG': Fore.BLUE,
        'INFO': Fore.GREEN,
        'WARNING': Fore.YELLOW,
        'ERROR': Fore.RED,
        'CRITICAL': Fore.RED + Style.BRIGHT,
    }

    def format(self, record):
        log_color = self.COLORS.get(record.levelname, Style.RESET_ALL)
        message = super().format(record)
        return f"{log_color}{message}{Style.RESET_ALL}"


LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,

    'formatters':{
        'colored_formatter':{
            '()': ColoredFormatter,
            'format': '[%(filename)s:%(funcName)s:%(lineno)d,] %(message)s'
        },
    },
    'handlers':{
        'stream_handler': {
            'class': 'logging.StreamHandler',
            'formatter': 'colored_formatter',
            'stream': sys.stdout,
        },
    },
    'loggers': {
        'my_logger': {
            'handlers': ['stream_handler'],
            'level': 'DEBUG',
            'propagate': True
        }
    }
}

logging.config.dictConfig(LOGGING_CONFIG) # Apply logger settings globally
logger = logging.getLogger('my_logger')

if __name__ == "__main__":

    # Example log messages with colors
    logger.debug('This is a DEBUG message')
    logger.info('This is an INFO message')
    logger.warning('This is a WARNING message')
    logger.error('This is an ERROR message')
    logger.critical('This is a CRITICAL message')