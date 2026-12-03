# Lab Assignment No. 3. Car Service

**Student:** Vladislav Serchiziuc FAF-253
**Language:** Python 3

## 1. Interfaces

| Interface | Implementations |
|---|---|
| Sink | ConsoleSink, FileSink, MultiSink |
| Formatter | PatternFormatter, JsonFormatter |
| CarReader | JsonCarReader, LinesCarReader |
| Queue | CircularQueue, LinkedQueue, TwoStackQueue |
| Refuelable | ElectricStation, GasStation |
| Dineable | PeopleDinner, RobotDinner, NoDinner |

The behavior of `self.queue.dequeue()` in `CarStation.serveCars` is determined by the queue object at runtime. The circular queue advances its head index, the linked queue detaches its first node, and the two-stack queue transfers elements when its output stack becomes empty. All three serve cars in arrival order. These same classes are also tested with integers at startup.

StationFactory selects the queue, fuel service, and restaurant from the station configuration line. LoggerFactory selects the log sinks and format, while create_reader selects the input reader based on the file extension. The concrete queue classes are also used in test_queues. All fuel services and restaurants receive a shared Stats object.

## 2. Null Object

If the absence of a restaurant were represented by None, the check would look like this:

```python
not car.isDining or (self.dining is not None and self.dining.accepts(car.passengers))
```

In the actual code, the dining condition is shorter:

```python
not car.isDining or self.dining.accepts(car.passengers)
```

For the NONE setting, the factory creates NoDinner. Its accepts method always returns False, and serveDinner does nothing. A car that does not request a meal automatically passes the restaurant check. Similarly, logging could be disabled by using a sink with an empty write method.

## 3. Exceptions

- InvalidCarException is raised when an invalid car record is parsed. The reader logs the reason at the ERROR level, increments REJECTED, and moves on to the next record.
- QueueEmptyException signals an attempt to remove an item from an empty queue. This makes it possible to distinguish an actual None value stored in the queue from the absence of an item. QueueFullException protects a full circular queue. Both exceptions are tested in test_queues. When routing cars, the dispatcher checks whether a queue is full in advance and tries the next station.
- NoStationException means that no suitable station has available space. The main loop logs an ERROR and increments UNSERVED.
- A ConfigException caused by an invalid station configuration is caught for that line. The remaining stations continue to operate. Failure to read the configuration or input file, an unknown log level, or an unknown sink terminates the run with a short message. Missing logging settings are replaced with defaults, and a WARN message is logged. The default filename for a file sink is app.log.

## 4. Results

From the root of the extracted project:

```sh
cd car_station
python3 generator.py --seed 42 --chaos 5 --format lines
python3 main.py stations-good.conf
python3 main.py stations-broken.conf
```

Without arguments, main.py uses stations.conf and the original cars.json. Both formats, JSON and TXT, were tested for each dataset in the table. In cells containing paired values, the program result is on the left and the generator's value is on the right. The expected number of cars served is TOTAL minus REJECTED.

| Seed | Chaos | Configuration | Served | Rejected | Unserved | ELECTRIC consumption | GAS consumption |
|---:|---:|---|---:|---:|---:|---:|---:|
| 42 | 0 | good | 30 / 30 | 0 / 0 | 0 | 445 / 445 | 460 / 460 |
| 42 | 0 | broken | 13 / 30 | 0 / 0 | 17 | 226 / 445 | 185 / 460 |
| 42 | 5 | good | 30 / 30 | 5 / 5 | 0 | 445 / 445 | 460 / 460 |
| 42 | 5 | broken | 13 / 30 | 5 / 5 | 17 | 294 / 445 | 149 / 460 |
| 7 | 0 | good | 30 / 30 | 0 / 0 | 0 | 454 / 454 | 415 / 415 |
| 7 | 0 | broken | 14 / 30 | 0 / 0 | 16 | 242 / 454 | 162 / 415 |
| 7 | 5 | good | 30 / 30 | 5 / 5 | 0 | 454 / 454 | 415 / 415 |
| 7 | 5 | broken | 16 / 30 | 5 / 5 | 14 | 295 / 454 | 195 / 415 |

With the good configuration, all counters matched the generator's values, including the passenger counts for cars without meal requests and DINING_BY. SEED is read from stats.json in the same directory and used as a dataset label. For seed 42 and chaos 5, 30 of the 35 records were served and 5 were rejected. Meals were provided to 8 cars carrying people and 8 cars carrying robots.

In the broken configuration, station east specifies the unknown queue type teleport, west specifies the fuel type DIESEL, and south omits the circular queue capacity. The remaining stations are north, which has space for two electric cars and a restaurant for people, and tiny, which has space for one gas-powered car and no restaurant. When a car requests an unsupported meal or a compatible queue is full, it is counted as UNSERVED. Its consumption and passengers are excluded from the service statistics. The generator counts every valid car.

In a separate check, five gas-powered cars arrived consecutively without requesting meals. The first queue held four cars; the dispatcher logged a WARN for the fifth and routed it to the next station. All five were served.

## 5. Discussion

The hard point is when counters are updated. For example, a valid gas-powered car carrying robots may remain unserved in the broken configuration. Therefore, the reader tracks the number of records read, while consumption and passenger counts are updated during refueling. The meal counter is updated when food is served. As a future improvement, the queue checks could be moved out of main into a separate test suite.

Link to the Branch: https://github.com/BlackChampignon/oop_labs/tree/car_station