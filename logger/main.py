import argparse

from logger import *


def main():
    both = MultiSink([ConsoleSink(), FileSink("app.log")])
    message = 'No station for car "7"'

    Logger("Dispatcher", PatternFormatter(), both).error(message)
    Logger("Dispatcher", JsonFormatter(), both).error(message)


if __name__ == "__main__":
    main()