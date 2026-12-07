"""Generate random integer instances in the project's OPL .dat format."""

import random
from pathlib import Path

from ValidateConfig import ValidateConfig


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
            instance = {key: config[key] for key in ("N", "L", "U", "T")}
            instance["P"] = [random.randint(config["minProfit"], config["maxProfit"])
                             for _ in range(instance["N"])]
            instance["E"] = [random.randint(config["minEnergy"], config["maxEnergy"])
                             for _ in range(instance["N"])]
            ValidateConfig.validate_instance(instance)
            path = output / f'{config["fileNamePrefix"]}_{i}.{config["fileNameExtension"]}'
            with path.open("w", encoding="utf-8") as file:
                for key in ("N", "L", "U", "T"):
                    file.write(f"{key} = {instance[key]};\n")
                for key in ("P", "E"):
                    file.write(f'{key} = [ {" ".join(map(str, instance[key]))} ];\n')
            paths.append(path)
        return paths
