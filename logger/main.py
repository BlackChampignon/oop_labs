import argparse

from logger import *


def main():
    both = MultiSink([ConsoleSink(), FileSink("app.log")])
    logger = Logger("Main", both)
    logger.info("Hello")


if __name__ == "__main__":
    main()