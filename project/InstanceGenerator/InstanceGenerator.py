"""Generate random integer instances in the project's OPL .dat format."""

import random
from array import array
from collections import deque
from math import isqrt
from pathlib import Path

from ValidateConfig import ValidateConfig


# we use dp to calculate the max profit obtainable with our values of P, U, L
def max_profit(profits, L, U):
    prefix = array("q", [0])
    for profit in profits:  # precalculate max profit at every index
        prefix.append(prefix[-1] + profit)

    best = array("q", [0] * L)  # the L first will be 0
    candidates = deque()

    # we use best as our dp array, we obtain the best of start - 1 (to leave an empty space,
    # start represents the previous to the initial taken)
    # and the calculate the solution prefix[end] - prefix[start] + best[start-1]
    # this gives us the best solution for each end.
    for end in range(L, len(profits) + 1):
        start = end - L
        score = best[max(0, start - 1)] - prefix[start]
        while (
            candidates and candidates[-1][1] <= score
        ):  # we clear equal or worse candidates
            candidates.pop()

        candidates.append((start, score))

        while (
            candidates and candidates[0][0] < end - U
        ):  # we clear unfeasible candidates
            candidates.popleft()

        # we carry the best forward or replace it with our new calculated best
        value = best[-1]
        if candidates:
            value = max(value, prefix[end] + candidates[0][1])
        best.append(value)

    return best[-1]


class InstanceGenerator:
    def __init__(self, config, config_directory):
        ValidateConfig.validate(config)
        self.config = config
        self.config_directory = Path(config_directory)

    def generate(self):
        config = self.config
        output = self.config_directory / config["instancesDirectory"]
        output.mkdir(parents=True, exist_ok=True)
        paths = []
        for i in range(config["numInstances"]):
            n = config["N"]
            minimum = random.randint(1, min(int(1.5 * isqrt(n)), n))
            maximum = random.randint(min(n, minimum), min(n, 4 * minimum))
            instance = {"N": n, "L": minimum, "U": maximum}
            instance["P"] = [
                random.randint(config["minProfit"], config["maxProfit"])
                for _ in range(instance["N"])
            ]
            instance["E"] = [
                random.randint(config["minEnergy"], config["maxEnergy"])
                for _ in range(instance["N"])
            ]
            instance["T"] = (
                config["targetPercent"]
                * max_profit(instance["P"], minimum, maximum)
                // 100
            )
            ValidateConfig.validate_instance(instance)
            suffix = f"_{i}" if config["numInstances"] > 1 else ""
            path = (
                output
                / f"{config['fileNamePrefix']}{suffix}.{config['fileNameExtension']}"
            )
            with path.open("w") as file:
                for key in ("N", "L", "U", "T"):
                    file.write(f"{key} = {instance[key]};\n")
                for key in ("P", "E"):
                    file.write(f"{key} = [ {' '.join(map(str, instance[key]))} ];\n")
            paths.append(path)
        return paths
