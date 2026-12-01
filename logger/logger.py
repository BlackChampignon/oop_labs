from datetime import datetime
# import random
import re
from typing import Protocol
import json


class Sink(Protocol):
    def write(self, line: str) -> None:
        ...


class ConsoleSink:
    def write(self, line: str) -> None:
        print(line)


class FileSink:
    def __init__(self, filename: str):
        self._filename = filename

    def write(self, line: str) -> None:
        with open(self._filename, "a", encoding="utf-8") as file:
            file.write(line + "\n")


class MultiSink:
    def __init__(self, sinks: list[Sink]):
        self._sinks = list(sinks)

    def write(self, line: str) -> None:
        for sink in self._sinks:
            sink.write(line)


class Formatter(Protocol):
    def format(self, time, level, name, message):
        ...


class PatternFormatter:
    def __init__(self, pattern = "[%t] [%l] %n: %m"):
        self._pattern = pattern

    def format(self, time: str, level: str, name: str, message: str):
        values = {
            "%t": time,
            "%l": level,
            "%n": name,
            "%m": message,
        }
        return re.sub(
            r"%[tlnm]",
            lambda match: values[match.group()],
            self._pattern,
        )


class JsonFormatter:
    def format(self, time: str, level: str, name: str, message: str) -> str:
        return json.dumps(
            {
                "time": time,
                "level": level,
                "logger": name,
                "message": message,
            },
            ensure_ascii=False,
        )


class Logger:
    # Log levels (static)
    priorities = {
        "TRACE": 0,
        "INFO": 1,
        "WARN": 2,
        "ERROR": 3,
    }
    level = "INFO"

    # format = "[%t] [%l] %n: %m"

    # this one is static too ig
    # RANDOM_MESSAGES = [
    #     ("Entering method", "Step completed", "Checking internal state"),
    #     ("Operation completed", "Everything looks good", "Here is your result"),
    #     ("Something unexpected happened", "Value looks unusual", "Check the input"),
    #     ("Operation failed", "Invalid input", "Something went wrong"),
    # ]

    def __init__(self, name, formatter: Formatter, sink: Sink):
        self._name = name
        self._sink: Sink = sink
        self._formatter = formatter

    @staticmethod
    def set_level(new_level):
        if new_level not in Logger.priorities:
            raise ValueError("Unknown log level")
        Logger.level = new_level

    @staticmethod
    def set_format(new_format):
        Logger.format = new_format

    def log(self, msg_level, message):
        if msg_level not in Logger.priorities:
            raise ValueError("Unknown log level")

        if Logger.priorities[msg_level] < Logger.priorities[Logger.level]:
            return

        values = [datetime.now().strftime("%H:%M:%S"), msg_level, self._name, message]

        # if "%r" in Logger.format:
        #     index = Logger.priorities[msg_level]
        #     values["%r"] = random.choice(Logger.RANDOMS_MESSAGES[index])

        output = self._formatter.format(*values)

        # output = re.sub(
        #     r"%[tmnlr]",
        #     lambda match: values[match.group()],
        #     Logger.format,
        # )

        self._sink.write(output)

    def trace(self, message):
        self.log("TRACE", message)

    def info(self, message):
        self.log("INFO", message)

    def warn(self, message):
        self.log("WARN", message)

    def error(self, message):
        self.log("ERROR", message)
