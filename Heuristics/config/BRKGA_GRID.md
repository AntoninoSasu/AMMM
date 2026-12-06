# BRKGA parameter grid

Run commands from the `Heuristics` directory:

```sh
PYTHONPATH=..:../P2 python3 Main.py --tune config/brkga_grid.json
```

Edit `brkga_grid.json` to select input files, repetitions, seconds per run, output directory, random seed, and candidate values for the four parameters. Paths are relative to the current working directory. Every combination is tested on every instance and repetition. Total runs equal combinations × instances × repetitions.

`workers` sets how many combinations run in separate processes at once; set it to `1` for sequential execution. Results for each combination are written when all its runs finish. With several workers, CPU contention can reduce the generations completed during the wall-clock time limit, so use a consistent worker count and consider comparing finalists sequentially. Wall-clock time will not necessarily decrease in direct proportion to workers.

Each worker prints a start line and a progress line after every completed generation, including the instance, repetition, parameters, best objective and elapsed solver time. The deadline is checked between individuals; a partially evaluated generation contributes its best individual but is not counted as a completed generation. The deadline can be exceeded by the time needed to finish one individual. The preliminary greedy solution and setup occur before the BRKGA timer starts.

`runs.csv` contains every run, and `summary.csv` ranks combinations by the fewest infeasible runs and then the lowest average objective across feasible runs. Its standard deviation includes differences between instances as well as repetitions. Examine individual-instance results too: averaging raw objective values across different instances can conceal differences. The same seed is used for corresponding instance/repetition pairs across combinations, but a time limit and different population sizes mean runs can consume different numbers of random values. Time-limited runs are not necessarily exactly reproducible.

To use a selected combination, copy its values into `config.dat`, choose the input and time limit, then run normally:

```sh
PYTHONPATH=..:../P2 python3 Main.py
```

Tuning does not change `config.dat` or overwrite its solution file. Running tuning again with the same output directory replaces its CSV files.
