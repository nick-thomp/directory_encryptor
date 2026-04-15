# util/logging_config.py

import logging
import sys


def configure_logging(quiet: bool = False):
    """
    Configure global logging for the application.
    Quiet mode raises the log level to WARNING.
    """

    level = logging.WARNING if quiet else logging.INFO

    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
        force=True,  # ensure our config always applies
    )
