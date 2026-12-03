from datetime import datetime
# import random
import re
from typing import Protocol
import json


class ConfigException(Exception):
    pass


class Config:
    def __init__(self, values):
        self._values = dict(values)

    @classmethod
    def load(cls, filename):
        values = {}

        with open(filename, "r", encoding="utf-8") as file:
            for number, line in enumerate(file, start=1):
                line = line.strip()

                if not line or line.startswith("#"):
                    continue

                if "=" not in line:
                    raise ConfigException(
                        f"Line {number}: expected key = value"
                    )

                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()

                if not key:
                    raise ConfigException(
                        f"Line {number}: key cannot be empty"
                    )

                values[key] = value

        return cls(values)

    def get(self, key):
        return self._values.get(key)

    def items(self):
        return self._values.items()

    def getOr(self, key, defaultValue):
        value = self.get(key)
        return defaultValue if value is None else value

    def __getitem__(self, key):
        return self.get(key)


class Sink(Protocol):
    def write(self, line):
        ...


class ConsoleSink:
    def write(self, line):
        print(line)


class FileSink:
    def __init__(self, filename):
        self._filename = filename

    def write(self, line):
        with open(self._filename, "a", encoding="utf-8") as file:
            file.write(line + "\n")


class MultiSink:
    def __init__(self, sinks):
        self._sinks = list(sinks)

    def write(self, line):
        for sink in self._sinks:
            sink.write(line)


class Formatter(Protocol):
    def format(self, time, level, name, message):
        ...


class PatternFormatter:
    def __init__(self, pattern = "[%t] [%l] %n: %m"):
        self._pattern = pattern

    def format(self, time, level, name, message):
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
    def format(self, time, level, name, message):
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

    def __init__(self, name, formatter, sink, level = "INFO"):
        self._name = name
        self._sink = sink
        self._formatter = formatter
        self.set_level(level)

    def set_level(self, new_level):
        if new_level not in Logger.priorities:
            raise ValueError("Unknown log level")
        self._level = new_level

    def log(self, msg_level, message):
        if msg_level not in Logger.priorities:
            raise ValueError("Unknown log level")

        if Logger.priorities[msg_level] < Logger.priorities[self._level]:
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


class LoggerFactory:
    def __init__(self, config):
        self._config = config

    def create(self, name):
        level = self._config.getOr("log.level", "INFO")

        if level not in Logger.priorities:
            raise ConfigException(f"Unknown log level: {level}")

        format_name = self._config.getOr("log.format", "pattern")

        if format_name == "pattern":
            pattern = self._config.getOr(
                "log.pattern", "[%t] [%l] %n: %m"
            )
            formatter = PatternFormatter(pattern)
        elif format_name in ("json", "structured"):
            formatter = JsonFormatter()
        else:
            raise ConfigException(f"Unknown log format: {format_name}")

        sink_names = self._config.getOr("log.sinks", "console")
        sinks = []

        for sink_name in sink_names.split(","):
            sink_name = sink_name.strip()

            if sink_name == "console":
                sinks.append(ConsoleSink())
            elif sink_name == "file":
                filename = self._config.getOr("log.file", "app.log")

                if not filename:
                    raise ConfigException("log.file cannot be empty")

                sinks.append(FileSink(filename))
            else:
                raise ConfigException(f"Unknown log sink: {sink_name!r}")

        sink = sinks[0] if len(sinks) == 1 else MultiSink(sinks)

        logger = Logger(name, formatter, sink, level)
        defaults = {"log.level": "INFO", "log.format": "pattern", "log.sinks": "console"}
        if format_name == "pattern":
            defaults["log.pattern"] = "[%t] [%l] %n: %m"
        if "file" in [item.strip() for item in sink_names.split(",")]:
            defaults["log.file"] = "app.log"
        for key, value in defaults.items():
            if self._config.get(key) is None:
                logger.warn(f"Missing {key}, using {value}")
        return logger
