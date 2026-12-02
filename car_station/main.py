import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR.parent))

from logger.logger import Config, ConfigException, LoggerFactory
from car_station import CarReader, create_reader


def main():
    try:
        config = Config.load(str(BASE_DIR / "stations.conf"))
        logger = LoggerFactory(config).create("CarReader")

        input_name = config.get("input")

        if not input_name:
            raise ConfigException("Missing config key: input")

        input_path = BASE_DIR / input_name

        reader: CarReader = create_reader(input_path, logger)
        cars = reader.read_all(input_path)

    except (OSError, ConfigException, ValueError) as error:
        raise SystemExit(f"ERROR: {error}")

    print(f"TOTAL: {reader.total}")
    print(f"REJECTED: {reader.rejected}")
    print(f"VALID: {len(cars)}")

    # Проверяем счётчики чтения по результатам генератора.
    stats_path = BASE_DIR / "stats.json"

    if stats_path.exists():
        try:
            with open(stats_path, "r", encoding="utf-8") as file:
                expected = json.load(file)

            matches = (
                reader.total == expected["TOTAL"]
                and reader.rejected == expected["REJECTED"]
                and len(cars) == expected["TOTAL"] - expected["REJECTED"]
            )
        except (OSError, ValueError, KeyError, TypeError) as error:
            raise SystemExit(f"ERROR: invalid stats.json: {error}")

        print(f"Reader statistics match: {matches}")


if __name__ == "__main__":
    main()