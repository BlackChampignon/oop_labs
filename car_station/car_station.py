import json
from enum import Enum
from pathlib import Path
from typing import Protocol


class CarType(Enum):
    ELECTRIC = "ELECTRIC"
    GAS = "GAS"


class PassengerType(Enum):
    PEOPLE = "PEOPLE"
    ROBOTS = "ROBOTS"


class Car:
    def __init__(self, id, type, passengers, isDining, consumption):
        self.id = id
        self.type = type
        self.passengers = passengers
        self.isDining = isDining
        self.consumption = consumption


class InvalidCarException(Exception):
    pass


class ErrorLogger(Protocol):
    def error(self, message):
        ...


def parse_car(data):
    if not isinstance(data, dict):
        raise InvalidCarException("car ?: expected an object")

    car_id = data.get("id", "?")

    required = ("id", "type", "passengers", "isDining", "consumption")
    for field in required:
        if field not in data:
            raise InvalidCarException(
                f"car {car_id}: missing field {field}"
            )

    if type(car_id) is not int or car_id <= 0:
        raise InvalidCarException(f"car {car_id}: invalid id")

    try:
        car_type = CarType(data["type"])
    except ValueError:
        raise InvalidCarException(
            f"car {car_id}: unknown type {data['type']}"
        ) from None

    if data["passengers"] is None:
        raise InvalidCarException(f"car {car_id}: passengers cannot be null")

    try:
        passengers = PassengerType(data["passengers"])
    except ValueError:
        raise InvalidCarException(
            f"car {car_id}: unknown passengers {data['passengers']}"
        ) from None

    if type(data["isDining"]) is not bool:
        raise InvalidCarException(
            f"car {car_id}: isDining must be true or false"
        )

    consumption = data["consumption"]

    if type(consumption) is not int:
        raise InvalidCarException(
            f"car {car_id}: consumption must be an integer"
        )

    if consumption < 0:
        raise InvalidCarException(
            f"car {car_id}: consumption cannot be negative"
        )

    return Car(
        id=car_id,
        type=car_type,
        passengers=passengers,
        isDining=data["isDining"],
        consumption=consumption,
    )


class CarReader(Protocol):
    def read_all(self, filename):
        ...


class BaseCarReader:
    def __init__(self, logger):
        self._logger = logger
        self.total = 0
        self.rejected = 0

    def _reset(self):
        self.total = 0
        self.rejected = 0

    def _reject(self, error):
        self.rejected += 1
        self._logger.error(str(error))


class JsonCarReader(BaseCarReader):
    def read_all(self, filename):
        self._reset()

        with open(filename, "r", encoding="utf-8") as file:
            records = json.load(file)

        if not isinstance(records, list):
            raise ValueError("Cars JSON must contain an array")

        cars = []

        for record in records:
            self.total += 1

            try:
                car = parse_car(record)
                self._logger.trace(f"Read car {car.id}")
                cars.append(car)
            except InvalidCarException as error:
                self._reject(error)

        return cars


class LinesCarReader(BaseCarReader):
    def read_all(self, filename):
        self._reset()
        cars = []

        with open(filename, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()

                if not line:
                    continue

                self.total += 1

                try:
                    car = self._parse_line(line)
                    self._logger.trace(f"Read car {car.id}")
                    cars.append(car)
                except InvalidCarException as error:
                    self._reject(error)

        return cars

    def _parse_line(self, line):
        parts = line.split()
        car_id = parts[0]

        if len(parts) != 5:
            raise InvalidCarException(
                f"car {car_id}: expected 5 fields, got {len(parts)}"
            )

        id_text, type_text, passengers_text, dining_text, consumption_text = parts

        try:
            parsed_id = int(id_text)
        except ValueError:
            raise InvalidCarException(
                f"car {car_id}: id must be an integer"
            ) from None

        if dining_text not in ("true", "false"):
            raise InvalidCarException(
                f"car {car_id}: isDining must be true or false"
            )

        try:
            consumption = int(consumption_text)
        except ValueError:
            raise InvalidCarException(
                f"car {car_id}: consumption must be an integer"
            ) from None

        return parse_car({
            "id": parsed_id,
            "type": type_text,
            "passengers": (
                None if passengers_text == "null" else passengers_text
            ),
            "isDining": dining_text == "true",
            "consumption": consumption,
        })


def create_reader(
    filename,
    logger,
):
    extension = Path(filename).suffix.lower()

    if extension == ".json":
        return JsonCarReader(logger)

    if extension == ".txt":
        return LinesCarReader(logger)

    raise ValueError(f"Unsupported input format: {extension}")
