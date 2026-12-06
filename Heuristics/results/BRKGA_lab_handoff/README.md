# BRKGA lab results: handoff

This package contains the completed Part D(b) benchmark and the small-instance parameter study used to select its settings. Use `benchmark/runs.csv` to compare methods by matching instance filename, rather than matching only by size. Values are the results of one BRKGA run per instance; the three instances at each size are different problem instances, not three random repetitions of one instance.

## Benchmark setup

- 12 generated instances: 3 each at 50, 120, 300 and 1,000 tasks.
- BRKGA parameters: population multiplier 2.0; elite proportion 0.3; mutant proportion 0.2; elite inheritance probability 0.6.
- Limit: 600 seconds of BRKGA elapsed time per instance. Up to 8 instance runs executed concurrently.
- Seeds 42–53, one per instance, recorded in the CSV. The initial solution is produced by a greedy algorithm before BRKGA begins.
- The objective is the highest CPU load: max_c(used resources / CPU capacity). Lower is better. Feasibility requires every task to be assigned once and no CPU to exceed capacity.
- All 12 reported solutions were feasible. The saved assignment matrices were checked against the instance demands and capacities and their recomputed objectives match the CSV.

## Per-instance results

| Instance | Tasks | CPUs | Initial objective | Final objective | Completed generations | BRKGA seconds | Total solve seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| small_0 | 50 | 20 | 0.801908 | 0.721293 | 7039 | 600.001 | 599.999 |
| small_1 | 50 | 20 | 0.683608 | 0.650220 | 7047 | 600.001 | 599.999 |
| small_2 | 50 | 20 | 0.684723 | 0.657918 | 6999 | 600.001 | 599.999 |
| med_0 | 120 | 60 | 0.619950 | 0.619950 | 420 | 600.004 | 600.010 |
| med_1 | 120 | 60 | 0.592981 | 0.592981 | 416 | 600.006 | 600.013 |
| med_2 | 120 | 60 | 0.568183 | 0.568183 | 417 | 600.001 | 600.008 |
| large_0 | 300 | 100 | 0.875293 | 0.832308 | 44 | 600.027 | 600.068 |
| large_1 | 300 | 100 | 0.880012 | 0.846758 | 43 | 600.007 | 600.049 |
| large_2 | 300 | 100 | 0.919038 | 0.881522 | 54 | 600.016 | 600.062 |
| xl_0 | 1000 | 500 | 0.558010 | 0.558010 | 0 | 600.072 | 600.723 |
| xl_1 | 1000 | 500 | 0.576246 | 0.576246 | 0 | 600.090 | 600.737 |
| xl_2 | 1000 | 500 | 0.557577 | 0.557577 | 0 | 600.140 | 600.787 |

## Files

- `benchmark/runs.csv`: full precision, one row per instance; the main file for comparison with GRASP, greedy + local search and CPLEX.
- `benchmark/by_size.csv`: averages and feasibility counts across the three instances in each size category.
- `benchmark/settings.json`: settings captured by the benchmark when it ran.
- `benchmark/solutions/`: final task-to-CPU assignment matrices. Each `.sol` name matches an input instance.
- `benchmark/figures/`: original SVG charts of objective, completed generations and total solve time against size.
- `instances/`: all 12 input `.dat` files used for the benchmark.
- `tuning/runs.csv`: 432 runs, 72 parameter combinations, three repetitions each on small_0 and small_1.
- `tuning/summary.csv`: means by parameter combination; the winner has mean 0.6868400990120765 across its six runs.
- `tuning/current_grid_settings.json`: grid configuration currently on disk; supplied as context rather than a captured run snapshot.
- `tuning/figures/`: PNG figures from the parameter study.

Paths inside the original CSV and settings are relative to the original project and will not resolve inside this package. Match files by their basename; copies are under `instances/` and `benchmark/solutions/`.

## Benchmark CSV data dictionary

| Column | Meaning |
|---|---|
| instance, size, tasks, cpus | Dataset path, size category and problem dimensions. |
| seed | Random seed used for this run. |
| IndividualsMultiplier, eliteProp, mutantProp, inheritanceProb | Parameters used for the run. Population size is `int(IndividualsMultiplier × tasks)`. |
| status | `feasible`, `infeasible`, or `error`. |
| objective | Final best maximum CPU load, as a fraction. Blank for an infeasible result. |
| initial_greedy_objective | Objective of the initial greedy solution; blank if infeasible. |
| generations | Fully evaluated generations. An incomplete final generation is not counted. |
| individuals_decoded | Number of newly decoded chromosomes, including any from an incomplete final generation. |
| brkga_seconds | Time in the BRKGA solver, excluding the initial greedy construction and initial population construction. |
| total_solve_seconds | Wall time including instance setup, the greedy construction, and BRKGA; excludes input file parsing and solution file writing. |
| time_to_best_seconds | BRKGA elapsed time when the final best was recorded (after population evaluation). Zero if the initial greedy solution remained best. |
| solution_file, error | Path to saved solution in original project, and any error text. |

For generations per minute, calculate `generations × 60 / brkga_seconds` separately for each run. To report by size, average the three per-instance rates.

## Interpretation and limitations

- The stop condition is checked between individuals; a run can exceed 600 seconds by the time needed to finish one individual. The algorithm runs for the full limit even if its best result was found earlier, so runtime near 600 seconds is not time-to-first-solution.
- All XL runs completed zero full generations within 600 seconds. They still decoded more than 1,000 individuals apiece, and any improvement in a partial generation would have been retained. Zero generations does not mean zero work.
- Eight concurrent runs share CPU resources. Different work may overlap during different phases, and the final wave has fewer competitors. Absolute solve-time comparisons against other methods need comparable hardware, concurrency and timing definitions.
- On the three medium instances the final objective equals the initial greedy objective; on small and large instances BRKGA found improvements. The result is not proof of optimality.
- The selected parameters were tuned on small_0 and small_1. Those two benchmark instances are therefore not independent held-out tests of parameter selection; report this when discussing generalization.
- Only one random seed was used per benchmark instance, so the benchmark cannot quantify run-to-run variation on a given instance. The tuning file contains three repetitions per configuration and tuning instance.
- Final objectives and generation totals are recorded; generation-by-generation objective history and convergence curves were not saved in this benchmark.
- The separate earlier large-instance tuning experiment exceeded its 60-second target and completed only the first generation, so it cannot establish a best elite, mutant or inheritance setting. It is not part of this benchmark dataset.
