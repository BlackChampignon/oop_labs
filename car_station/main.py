import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR.parent))

from logger.logger import Config, ConfigException, LoggerFactory
from car_station import create_reader
from services import Stats
from stations import StationFactory, Dispatcher, NoStationException

from queues import (
    CircularQueue,
    LinkedQueue,
    TwoStackQueue,
    QueueEmptyException,
    QueueFullException,
)


def test_queues():
    queues = [
        CircularQueue(3),
        LinkedQueue(),
        TwoStackQueue(),
    ]

    for queue in queues:
        assert queue.isEmpty()

        queue.enqueue(10)
        queue.enqueue(20)
        queue.enqueue(30)

        assert queue.size() == 3

        if isinstance(queue, CircularQueue):
            assert queue.isFull()

            try:
                queue.enqueue(40)
            except QueueFullException:
                pass
            else:
                raise AssertionError("Full queue accepted an item")

        assert queue.dequeue() == 10

        queue.enqueue(40)

        assert queue.dequeue() == 20
        assert queue.dequeue() == 30
        assert queue.dequeue() == 40
        assert queue.isEmpty()
        assert not queue.isFull()

        try:
            queue.dequeue()
        except QueueEmptyException:
            pass
        else:
            raise AssertionError("Empty queue did not raise an exception")

        queue.enqueue(50)
        assert queue.dequeue() == 50
        assert queue.isEmpty()

        print(f"{type(queue).__name__}: OK")


def main():
    test_queues()

    path = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE_DIR / "stations.conf"

    try:
        config = Config.load(path)
        logger = LoggerFactory(config).create("CarStation")
        stats = Stats()
        factory = StationFactory(stats, logger)
        stations = []
        for key, value in config.items():
            if key.startswith("station."):
                try:
                    stations.append(factory.create(key[8:], value))
                except ConfigException as error:
                    logger.error(str(error))

        every = int(config.getOr("serve.every", "5"))
        if every < 1:
            raise ConfigException("serve.every must be positive")
        dispatcher = Dispatcher(stations, every, logger)
        if not config["input"]:
            raise ConfigException("Missing config key: input")
        input_path = path.parent / config["input"]
        reader = create_reader(input_path, logger)
        unserved = 0
        for car in reader.read_all(input_path):
            try:
                dispatcher.dispatch(car)
            except NoStationException as error:
                logger.error(str(error))
                unserved += 1
            dispatcher.advance()
        dispatcher.finish()
        summary = stats.summary(reader.total, reader.rejected, unserved)
        logger.info(f"Final stats: {json.dumps(summary)}")
        reference = input_path.with_name("stats.json")
        if reference.exists():
            with reference.open(encoding="utf-8") as file:
                expected = json.load(file)
            if not isinstance(expected, dict):
                raise ValueError("stats.json must contain an object")
            if "SEED" in expected:
                summary["SEED"] = expected["SEED"]
            matches = all(expected.get(key) == value for key, value in summary.items()
                          if key not in ("SEED", "SERVED", "UNSERVED"))
            print(f"Statistics match: {matches}")
        print(json.dumps(summary))
    except (OSError, ValueError, ConfigException) as error:
        raise SystemExit(f"ERROR: {error}")


if __name__ == "__main__":
    main()
