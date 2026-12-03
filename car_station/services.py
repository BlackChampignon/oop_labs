from typing import Protocol

from car_station import Car, CarType, PassengerType, ErrorLogger


class ServiceLogger(ErrorLogger, Protocol):
    def info(self, message):
        ...


class Stats:
    def __init__(self):
        self.electric = 0
        self.gas = 0
        self.electric_consumption = 0
        self.gas_consumption = 0
        self.people_dinners = 0
        self.robot_dinners = 0
        self.people = 0
        self.robots = 0

    def record_passengers(self, passengers):
        if passengers == PassengerType.PEOPLE:
            self.people += 1
        else:
            self.robots += 1

    def summary(self, total, rejected, unserved):
        served = self.electric + self.gas
        dining = self.people_dinners + self.robot_dinners
        return {
            "TOTAL": total,
            "REJECTED": rejected,
            "SERVED": served,
            "UNSERVED": unserved,
            "ELECTRIC": self.electric,
            "GAS": self.gas,
            "PEOPLE": self.people,
            "ROBOTS": self.robots,
            "DINING": dining, "NOT_DINING": served - dining,
            "DINING_BY": {"PEOPLE": self.people_dinners, "ROBOTS": self.robot_dinners},
            "CONSUMPTION": {"ELECTRIC": self.electric_consumption, "GAS": self.gas_consumption},
        }


class Refuelable(Protocol):
    def accepts(self, car_type):
        ...

    def refuel(self, car):
        ...


class Dineable(Protocol):
    def accepts(self, passengers):
        ...

    def serveDinner(self, car):
        ...


class ElectricStation:
    def __init__(self, stats, logger):
        self._stats = stats
        self._logger = logger

    def accepts(self, car_type):
        return car_type == CarType.ELECTRIC

    def refuel(self, car):
        if not self.accepts(car.type):
            raise ValueError(f"Electric station cannot refuel car {car.id}")

        self._logger.info(f"Refueling electric car {car.id}")
        self._stats.record_passengers(car.passengers)
        self._stats.electric += 1
        self._stats.electric_consumption += car.consumption


class GasStation:
    def __init__(self, stats, logger):
        self._stats = stats
        self._logger = logger

    def accepts(self, car_type):
        return car_type == CarType.GAS

    def refuel(self, car):
        if not self.accepts(car.type):
            raise ValueError(f"Gas station cannot refuel car {car.id}")

        self._logger.info(f"Refueling gas car {car.id}")
        self._stats.record_passengers(car.passengers)
        self._stats.gas += 1
        self._stats.gas_consumption += car.consumption


class PeopleDinner:
    def __init__(self, stats, logger):
        self._stats = stats
        self._logger = logger

    def accepts(self, passengers):
        return passengers == PassengerType.PEOPLE

    def serveDinner(self, car):
        if not self.accepts(car.passengers):
            raise ValueError(f"People restaurant cannot serve car {car.id}")

        if not car.isDining:
            return

        self._logger.info(f"Serving dinner to people in car {car.id}")
        self._stats.people_dinners += 1


class RobotDinner:
    def __init__(self, stats, logger):
        self._stats = stats
        self._logger = logger

    def accepts(self, passengers):
        return passengers == PassengerType.ROBOTS

    def serveDinner(self, car):
        if not self.accepts(car.passengers):
            raise ValueError(f"Robot restaurant cannot serve car {car.id}")

        if not car.isDining:
            return

        self._logger.info(f"Serving dinner to robots in car {car.id}")
        self._stats.robot_dinners += 1


class NoDinner:
    def accepts(self, passengers):
        return False

    def serveDinner(self, car):
        pass
