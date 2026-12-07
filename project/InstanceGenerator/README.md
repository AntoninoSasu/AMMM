# Project instance generator

Run from any directory:

```sh
python3 project/InstanceGenerator/Main.py project/InstanceGenerator/config/config_project.dat
```

Edit the configuration to choose `N`, `L`, `U`, `T`, inclusive integer bounds
for profit and energy, the number of instances, output path and random seed.
The output directory is relative to the configuration file. Files with the same
prefix and index are overwritten. Each `.dat` contains integer `N`, `L`, `U`,
`T`, `P`, and `E` values accepted by the project model.

The generator checks the input constraints but does not guarantee that the
profit target is achievable under the run-length constraints. A fixed seed and
the same configuration reproduce the same instances.
