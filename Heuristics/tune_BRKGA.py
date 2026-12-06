"""Run repeatable BRKGA parameter experiments without changing the base config."""

import copy
import csv
import itertools
import json
import math
import random
import statistics
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from Heuristics.datParser import DATParser
from Heuristics.validateInputDataP2 import ValidateInputData
from Heuristics.ValidateConfig import ValidateConfig
from Heuristics.Main import Main


PARAMETERS = ('IndividualsMultiplier', 'eliteProp', 'mutantProp', 'inheritanceProb')


def run_combination(base_config, values, instances, repetitions, duration, seed):
    """Run one combination in a process, with isolated random state."""
    parameters = dict(zip(PARAMETERS, values))
    results = []
    for instance_index, path in enumerate(instances):
        data = DATParser.parse(path)
        ValidateInputData.validate(data)
        for repetition in range(repetitions):
            run_seed = seed + instance_index * repetitions + repetition
            random.seed(run_seed)
            config = copy.deepcopy(base_config)
            config.solver = 'BRKGA'
            config.inputDataFile = path
            config.maxExecTime = duration
            config.verbose = False
            config.localSearch = False
            for name, value in parameters.items():
                setattr(config, name, value)
            label = (f'{Path(path).name} repetition {repetition + 1}/{repetitions} '
                     f'parameters={parameters}')
            print(f'[starting] {label}', flush=True)

            def progress(generation, fitness, elapsed, complete):
                status = 'generation' if complete else 'partial generation'
                print(f'[{status} {generation}] {label} '
                      f'best={fitness:.8f} elapsed={elapsed:.1f}s', flush=True)

            result = Main(config).run(data, return_result=True, save_solution=False,
                                      progress=progress)
            if not isinstance(result, tuple):
                raise RuntimeError(f'Solver failed for {path}, parameters {parameters}.')
            solution, solver = result
            feasible = solution.isFeasible() and math.isfinite(solution.getFitness())
            results.append({**parameters, 'instance': path, 'repetition': repetition + 1,
                            'seed': run_seed, 'feasible': feasible,
                            'objective': solution.getFitness() if feasible else '',
                            'generations': getattr(solver, 'generations', 0),
                            'elapsed_seconds': getattr(solver, 'elapsedEvalTime', 0)})
    return results


def run_grid_search(base_config, grid_path):
    with open(grid_path) as file:
        settings = json.load(file)
    grid = settings['parameters']
    instances = settings['instances']
    repetitions = settings['repetitions']
    duration = settings['maxExecTime']
    seed = settings.get('seed', 42)
    workers = settings.get('workers', 1)
    if not isinstance(workers, int) or isinstance(workers, bool) or workers < 1:
        raise ValueError('workers must be a positive integer.')
    if not instances or not isinstance(repetitions, int) or isinstance(repetitions, bool) or repetitions < 1:
        raise ValueError('Provide at least one instance and a positive integer number of repetitions.')
    if not isinstance(duration, (int, float)) or isinstance(duration, bool) or not math.isfinite(duration) or duration <= 0:
        raise ValueError('maxExecTime must be a positive finite number.')
    for name in PARAMETERS:
        if not isinstance(grid.get(name), list) or not grid[name]:
            raise ValueError(f'{name} must be a non-empty list.')
        if any(not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v) for v in grid[name]):
            raise ValueError(f'{name} must contain finite numbers.')
    combinations = list(itertools.product(*(grid[name] for name in PARAMETERS)))
    data_sets = []
    for path in instances:
        data = DATParser.parse(path)
        ValidateInputData.validate(data)
        data_sets.append((path, data))

    # Validate all combinations before starting a potentially long experiment.
    for values in combinations:
        config = copy.deepcopy(base_config)
        config.solver = 'BRKGA'
        config.inputDataFile = instances[0]
        config.maxExecTime = duration
        for name, value in zip(PARAMETERS, values):
            setattr(config, name, value)
        ValidateConfig.validate(config)
        for path, data in data_sets:
            population = int(config.IndividualsMultiplier * data.nTasks)
            elite = int(config.eliteProp * population)
            mutants = int(config.mutantProp * population)
            if elite < 1 or elite >= population or elite + mutants > population:
                raise ValueError(f'Invalid population counts for {path}: population={population}, elite={elite}, mutants={mutants}.')
        if config.inheritanceProb <= 0.5:
            raise ValueError('inheritanceProb must be greater than 0.5 for biased crossover.')

    output = Path(settings.get('outputDir', 'results/brkga_grid'))
    output.mkdir(parents=True, exist_ok=True)
    run_fields = [*PARAMETERS, 'instance', 'repetition', 'seed', 'feasible', 'objective', 'generations', 'elapsed_seconds']
    summary_fields = [*PARAMETERS, 'runs', 'feasible_runs', 'failed_runs', 'mean_objective', 'std_objective', 'mean_generations', 'mean_elapsed_seconds']
    summaries = []
    total = len(combinations) * len(instances) * repetitions
    print(f'Testing {len(combinations)} combinations, {total} runs, up to {duration} seconds per run, with {workers} worker(s).')
    with (output / 'runs.csv').open('w', newline='') as runs_file:
        writer = csv.DictWriter(runs_file, fieldnames=run_fields)
        writer.writeheader()
        count = 0
        with ProcessPoolExecutor(max_workers=workers) as executor:
            futures = {executor.submit(run_combination, base_config, values, instances,
                                       repetitions, duration, seed): values for values in combinations}
            for future in as_completed(futures):
                parameters = dict(zip(PARAMETERS, futures[future]))
                results = future.result()
                for row in results:
                    writer.writerow(row)
                    count += 1
                    print(f'[{count}/{total}] {row["instance"]} run {row["repetition"]}: '
                          f'objective={row["objective"] if row["feasible"] else "infeasible"}, '
                          f'generations={row["generations"]}; parameters={parameters}', flush=True)
                runs_file.flush()
                objectives = [r['objective'] for r in results if r['feasible']]
                summaries.append({**parameters, 'runs': len(results), 'feasible_runs': len(objectives),
                                  'failed_runs': len(results) - len(objectives),
                                  'mean_objective': statistics.mean(objectives) if objectives else '',
                                  'std_objective': statistics.stdev(objectives) if len(objectives) > 1 else '',
                                  'mean_generations': statistics.mean(r['generations'] for r in results),
                                  'mean_elapsed_seconds': statistics.mean(r['elapsed_seconds'] for r in results)})
    # Prefer reliable combinations first; compare mean fitness among equal failure counts.
    summaries.sort(key=lambda r: (r['failed_runs'], r['mean_objective'] if r['mean_objective'] != '' else math.inf))
    with (output / 'summary.csv').open('w', newline='') as summary_file:
        writer = csv.DictWriter(summary_file, fieldnames=summary_fields)
        writer.writeheader()
        writer.writerows(summaries)
    best = summaries[0]
    if best['feasible_runs']:
        tied = [row for row in summaries if row['failed_runs'] == best['failed_runs']
                and row['mean_objective'] != ''
                and math.isclose(row['mean_objective'], best['mean_objective'], rel_tol=0.0, abs_tol=1e-10)]
        print(f'One best tested combination: { {name: best[name] for name in PARAMETERS} }')
        print(f'Configurations tied within 1e-10: {len(tied)}')
        print(f'Mean objective: {best["mean_objective"]:.8f}; failed runs: {best["failed_runs"]}/{best["runs"]}')
    else:
        print('No feasible solution found in the experiment.')
    print(f'Results saved in {output}/runs.csv and {output}/summary.csv')
    return 0
