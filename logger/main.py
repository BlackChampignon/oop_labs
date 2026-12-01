import argparse
from pathlib import Path
from logger import *


def main():
    from pathlib import Path

    config_path = Path(__file__).with_name("stations.conf")

    try:
        config = Config.load(str(config_path))
        factory = LoggerFactory(config)
        logger = factory.create("Dispatcher")
    except FileNotFoundError:
        raise SystemExit(
            f"ERROR: config file not found: {config_path}"
        )
    except ConfigException as error:
        raise SystemExit(f"ERROR: {error}")

    logger.trace("Detailed information")
    logger.info("Application started")
    logger.warn("Something looks unusual")
    logger.error("Something went wrong")

if __name__ == "__main__":
    main()