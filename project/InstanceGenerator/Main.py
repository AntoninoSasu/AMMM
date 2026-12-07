"""Read a .dat configuration and generate project instances."""

import argparse
import re
from pathlib import Path

from InstanceGenerator import InstanceGenerator


def read_config(path):
    config = {}
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        match = re.fullmatch(r"([A-Za-z][A-Za-z0-9_]*)\s*=\s*([^;]+)\s*;", line)
        if not match:
            raise ValueError(f"{path}:{line_number}: expected name = value;")
        name, value = match.group(1), match.group(2).strip()
        if name in config:
            raise ValueError(f"{path}:{line_number}: duplicate parameter {name}")
        try:
            value = int(value)
        except ValueError:
            pass
        config[name] = value
    return config


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path, help="path to generator .dat configuration")
    args = parser.parse_args()
    try:
        config_path = args.config.resolve()
        config = read_config(config_path)
        for path in InstanceGenerator(config, config_path.parent).generate():
            print(path)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
