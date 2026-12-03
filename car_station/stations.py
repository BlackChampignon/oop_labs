from logger.logger import ConfigException
from queues import CircularQueue, LinkedQueue, TwoStackQueue
from services import ElectricStation, GasStation, PeopleDinner, RobotDinner, NoDinner


class NoStationException(Exception):
    pass


class CarStation:
    def __init__(self, name, queue, fuel, dining, logger):
        self.name = name
        self.queue = queue
        self.fuel = fuel
        self.dining = dining
        self.logger = logger

    def canServe(self, car):
        return self.fuel.accepts(car.type) and (
            not car.isDining or self.dining.accepts(car.passengers)
        )

    def addCar(self, car):
        self.queue.enqueue(car)
        self.logger.trace(f"Queued car {car.id} at {self.name}")

    def serveCars(self):
        count = self.queue.size()
        while not self.queue.isEmpty():
            car = self.queue.dequeue()
            if car.isDining:
                self.dining.serveDinner(car)
            self.fuel.refuel(car)
        self.logger.info(f"{self.name} served {count} cars")


class StationFactory:
    def __init__(self, stats, logger):
        self.stats = stats
        self.logger = logger

    def create(self, name, line):
        parts = line.split()
        if not name or len(parts) not in (3, 4):
            raise ConfigException(f"Invalid station {name}: {line}")
        fuel, dining, queue = parts[:3]
        fuels = {"ELECTRIC": ElectricStation, "GAS": GasStation}
        restaurants = {"PEOPLE": PeopleDinner, "ROBOTS": RobotDinner}
        if fuel not in fuels:
            raise ConfigException(f"{name}: unknown fuel {fuel}")
        if dining != "NONE" and dining not in restaurants:
            raise ConfigException(f"{name}: unknown restaurant {dining}")
        if queue == "circular":
            if len(parts) != 4 or not parts[3].isascii() or not parts[3].isdigit() or int(parts[3]) < 1:
                raise ConfigException(f"{name}: circular queue needs a positive capacity")
            waiting = CircularQueue(int(parts[3]))
        elif queue in ("linked", "two-stack"):
            if len(parts) == 4 and parts[3] != "0":
                raise ConfigException(f"{name}: {queue} has no capacity limit")
            waiting = LinkedQueue() if queue == "linked" else TwoStackQueue()
        else:
            raise ConfigException(f"{name}: unknown queue {queue}")
        restaurant = NoDinner() if dining == "NONE" else restaurants[dining](self.stats, self.logger)
        station = CarStation(name, waiting, fuels[fuel](self.stats, self.logger), restaurant, self.logger)
        self.logger.info(f"Built {name}: {line}")
        return station


class Dispatcher:
    def __init__(self, stations, every, logger):
        self.stations = stations
        self.every = every
        self.logger = logger
        self.count = 0

    def dispatch(self, car):
        for station in self.stations:
            if station.canServe(car):
                if station.queue.isFull():
                    self.logger.warn(f"{station.name} is full for car {car.id}, trying next station")
                    continue
                station.addCar(car)
                return
        raise NoStationException(f"No station for car {car.id}")

    def advance(self):
        self.count += 1
        if self.count % self.every == 0:
            self.finish()

    def finish(self):
        for station in self.stations:
            station.serveCars()
