import argparse
import json
import random
import time


def make_car():
    return {
        "type": random.choice(["ELECTRIC", "GAS"]),
        "passengers": random.choice(["PEOPLE", "ROBOTS"]),
        "isDining": random.choice([True, False]),
        "consumption": random.randint(10, 50),
    }


def break_car(car):
    error = random.randint(1, 5)

    if error == 1:
        car["type"] = "HYDROGEN"
    elif error == 2:
        car["passengers"] = None
    elif error == 3:
        car["consumption"] = -car["consumption"]
    elif error == 4:
        del car["isDining"]
    else:
        car["consumption"] = "lots"


def main():
    parser = argparse.ArgumentParser(description="Car generator")
    parser.add_argument("--count", type=int, default=30, help="Number of good cars")
    parser.add_argument("--chaos", type=int, default=0, help="Number of broken cars")
    parser.add_argument("--seed", type=int, default=None, help="Seed for random generator")
    parser.add_argument("--format", choices=["json", "lines"], default="json")
    args = parser.parse_args()

    if args.count < 0 or args.chaos < 0:
        parser.error("Number of cars can't be negative")
    if args.seed is not None and args.seed < 0:
        parser.error("Seed can't be negative")

    seed = args.seed if args.seed is not None else int(time.time())
    random.seed(seed)

    cars = []
    stats = {
        "SEED": seed,
        "TOTAL": args.count + args.chaos,
        "REJECTED": args.chaos,
        "ELECTRIC": 0,
        "GAS": 0,
        "PEOPLE": 0,
        "ROBOTS": 0,
        "DINING": 0,
        "NOT_DINING": 0,
        "DINING_BY": {"PEOPLE": 0, "ROBOTS": 0},
        "CONSUMPTION": {"ELECTRIC": 0, "GAS": 0},
    }

    # Cars create (good ones)
    for _ in range(args.count):
        car = make_car()
        cars.append(car)

        car_type = car["type"]
        passengers = car["passengers"]
        stats[car_type] += 1
        stats[passengers] += 1
        stats["CONSUMPTION"][car_type] += car["consumption"]

        if car["isDining"]:
            stats["DINING"] += 1
            stats["DINING_BY"][passengers] += 1
        else:
            stats["NOT_DINING"] += 1

    # Broken Cars
    for _ in range(args.chaos):
        car = make_car()
        break_car(car)
        cars.append(car)

    random.shuffle(cars)
    for number, car in enumerate(cars, start=1):
        cars[number - 1] = {"id": number, **car}

    if args.format == "json":
        filename = "cars.json"
        with open(filename, "w", encoding="utf-8", newline="\n") as file:
            json.dump(cars, file, indent=4)
            file.write("\n")
    else:
        filename = "cars.txt"
        with open(filename, "w", encoding="utf-8", newline="\n") as file:
            for car in cars:
                values = []
                for value in car.values():
                    if isinstance(value, str):
                        values.append(value)
                    else:
                        values.append(json.dumps(value))
                file.write(" ".join(values) + "\n")

    with open("stats.json", "w", encoding="utf-8", newline="\n") as file:
        json.dump(stats, file, indent=4)
        file.write("\n")

    print(f"Wrote {len(cars)} cars to {filename} ({args.chaos} broken), seed {seed}")
    print(json.dumps(stats, indent=4))


if __name__ == "__main__":
    main()
