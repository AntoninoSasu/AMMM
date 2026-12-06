# Part D(b): BRKGA instance benchmark

From the `Heuristics` directory:

```sh
PYTHONPATH=..:../P2 python3 Main.py --benchmark config/brkga_part_d_b.json
```

The settings file lists the 12 generated instances, 8 workers, a 600-second BRKGA time limit per instance, a seed, and the parameter combination selected in the small-instance tuning study. Each instance has one independent run, and its seed is the base seed plus its position in the file. The settings file is saved with the results. The selected parameters may not be optimal for other sizes.

Results are written incrementally to `runs.csv`; `by_size.csv` and the three SVG figures are generated when all jobs finish. The run log distinguishes infeasible cases and execution errors; the process exits with a nonzero status if any worker errors. Existing `runs.csv` is never overwritten: choose a different `outputDir` for another experiment.

Each feasible result has its assignment in `solutions/`. Quality is the maximum CPU load (lower is better). Generations count fully evaluated generations; a partially evaluated generation contributes its best evaluated individual but does not increment the count. The time limit is checked between decoded individuals and can overrun by one individual. The preliminary greedy solution and construction of the initial population happen outside the BRKGA timer. `brkga_seconds` measures the timed solver; `total_solve_seconds` includes greedy initialization and is used in the solve-time chart. Input parsing and saving the solution are excluded from both. `time_to_best_seconds` is elapsed BRKGA time when the best solution was recorded, or zero when the initial greedy solution remains best. The solver runs for the full limit even when it finds the best solution earlier, so total solve times will generally be close to or above 600 seconds.

The figures plot individual instances and size means. Quality means exclude infeasible solutions; check counts in `by_size.csv`. The values at a given size represent different instances, not repeated random trials of the same instance. Concurrent workers compete for CPU resources, and the final wave can have fewer competing workers; compare runtimes with other methods under comparable resource conditions.
