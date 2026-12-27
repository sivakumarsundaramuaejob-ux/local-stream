"""Emit one JSON order per line."""
import argparse
import json
import random
import time
from datetime import datetime, timezone
from itertools import count

menu = {"espresso": 900, "latte": 1500, "tea": 750}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, help="stop after this many orders")
    parser.add_argument("--interval", type=float, default=1, help="seconds between orders")
    args = parser.parse_args()
    if args.interval < 0 or (args.count is not None and args.count < 1):
        parser.error("use a positive count and a nonnegative interval")

    for order_id in count(1):
        item = random.choice(list(menu))
        order = {
            "id": order_id,
            "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "item": item,
            "amount_fils": menu[item],
        }
        print(json.dumps(order), flush=True)
        if order_id == args.count:
            break
        time.sleep(args.interval)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
