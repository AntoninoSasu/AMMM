import argparse
from pathlib import Path

from InstanceGenerator import InstanceGenerator


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("N", type=int, help="number of time periods (at least 1)")
    parser.add_argument("target_percentage", type=int, help="target as a percentage of maximum profit (0–100)")
    parser.add_argument("name", help="output filename")
    args = parser.parse_args()
    name = args.name if args.name.endswith(".dat") else args.name + ".dat"
    settings = {
        "instancesDirectory": "output",
        "fileNamePrefix": name[:-4],
        "fileNameExtension": "dat",
        "numInstances": 1,
        "N": args.N,
        "targetPercentage": args.target_percentage,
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
