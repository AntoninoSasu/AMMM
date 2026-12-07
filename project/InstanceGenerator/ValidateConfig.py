"""Validation for generator settings and generated project instances."""


def _integer(name, value, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")


class ValidateConfig:
    @staticmethod
    def validate(config):
        required = ("instancesDirectory", "fileNamePrefix", "fileNameExtension",
                    "numInstances", "N", "L", "U", "T", "minProfit",
                    "maxProfit", "minEnergy", "maxEnergy")
        for name in required:
            if name not in config:
                raise ValueError(f"Missing configuration parameter: {name}")
        for name in ("instancesDirectory", "fileNamePrefix", "fileNameExtension"):
            if not isinstance(config[name], str) or not config[name].strip():
                raise ValueError(f"{name} must be a nonempty string")
        for name in ("fileNamePrefix", "fileNameExtension"):
            if any(c in config[name] for c in "/\\") or config[name] in (".", ".."):
                raise ValueError(f"{name} must not contain a path")
        _integer("numInstances", config["numInstances"], 1)
        for name in ("N", "L", "U"):
            _integer(name, config[name], 1)
        for name in ("T", "minProfit", "maxProfit", "minEnergy", "maxEnergy"):
            _integer(name, config[name])
        if not config["L"] <= config["U"] <= config["N"]:
            raise ValueError("Must satisfy 1 <= L <= U <= N")
        for minimum, maximum in (("minProfit", "maxProfit"), ("minEnergy", "maxEnergy")):
            if config[minimum] > config[maximum]:
                raise ValueError(f"{minimum} must be <= {maximum}")

    @staticmethod
    def validate_instance(instance):
        for name in ("N", "L", "U"):
            _integer(name, instance[name], 1)
        _integer("T", instance["T"])
        if not instance["L"] <= instance["U"] <= instance["N"]:
            raise ValueError("Must satisfy 1 <= L <= U <= N")
        for name in ("P", "E"):
            values = instance[name]
            if len(values) != instance["N"]:
                raise ValueError(f"{name} must contain exactly N values")
            for value in values:
                _integer(name, value)
