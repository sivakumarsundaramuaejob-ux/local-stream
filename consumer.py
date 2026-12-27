"""Read JSON orders from standard input and report sales in AED."""
import json
import sys


def consume(lines):
    total = 0
    for number, line in enumerate(lines, 1):
        order = json.loads(line)
        amount = order["amount_fils"]
        total += amount
        print(f'{order["time"]}  #{order["id"]:03}  {order["item"]:<10} '
              f'AED {amount / 100:5.2f}  |  {number} sold  |  '
              f'Total AED {total / 100:.2f}', flush=True)


if __name__ == "__main__":
    try:
        consume(sys.stdin)
    except KeyboardInterrupt:
        pass
