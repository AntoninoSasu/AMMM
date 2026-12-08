"""Generate an instance from its size, target percentage, and output filename."""

import argparse
from pathlib import Path

from InstanceGenerator import InstanceGenerator


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("N", type=int, help="number of time periods (at least 1)")
    parser.add_argument("target_percent", type=int, help="target as a percentage of maximum profit (0–100)")
    parser.add_argument("name", help="output filename, with or without .dat")
    args = parser.parse_args()
    name = args.name if args.name.endswith(".dat") else args.name + ".dat"
    if name in (".dat", "..dat") or Path(name).name != name or "\\" in name:
        parser.error("name must be a filename, not a path")
    settings = {
        "instancesDirectory": "output",
        "fileNamePrefix": name[:-4],
        "fileNameExtension": "dat",
        "numInstances": 1,
        "N": args.N,
        "targetPercent": args.target_percent,
        "minProfit": 0,
        "maxProfit": 10,
        "minEnergy": 0,
        "maxEnergy": 10,
    }
    try:
        output = Path(__file__).resolve().parent
        for path in InstanceGenerator(settings, output).generate():
            print(path)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
