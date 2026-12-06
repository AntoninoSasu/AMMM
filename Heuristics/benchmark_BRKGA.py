"""Run one time-limited BRKGA search per input instance in separate processes."""
import copy
import csv
import json
import math
import random
import statistics
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from Heuristics.datParser import DATParser
from Heuristics.validateInputDataP2 import ValidateInputData
from Heuristics.ValidateConfig import ValidateConfig
from Heuristics.Main import Main

PARAMETERS = ('IndividualsMultiplier', 'eliteProp', 'mutantProp', 'inheritanceProb')
FIELDS = ['instance', 'size', 'tasks', 'cpus', 'seed', *PARAMETERS, 'status',
          'objective', 'initial_greedy_objective', 'generations', 'individuals_decoded',
          'brkga_seconds', 'total_solve_seconds', 'time_to_best_seconds', 'solution_file', 'error']


def run_instance(base_config, spec, parameters, duration, seed, output):
    path, size = spec['path'], spec['size']
    data = DATParser.parse(path)
    ValidateInputData.validate(data)
    config = copy.deepcopy(base_config)
    config.solver = 'BRKGA'
    config.inputDataFile = path
    config.maxExecTime = duration
    config.verbose = False
    config.localSearch = False
    for name in PARAMETERS:
        setattr(config, name, parameters[name])
    random.seed(seed)
    name = Path(path).stem
    print(f'[starting] {name}: {data.nTasks} tasks, seed={seed}', flush=True)
    last_report = 0.0

    def progress(generation, fitness, elapsed, complete):
        nonlocal last_report
        if elapsed - last_report >= 60:
            status = 'generation' if complete else 'partial generation'
            print(f'[progress] {name}: {status} {generation}, best={fitness:.8f}, '
                  f'BRKGA time={elapsed:.1f}s', flush=True)
            last_report = elapsed

    started = time.perf_counter()
    result = Main(config).run(data, return_result=True, save_solution=False, progress=progress)
    total = time.perf_counter() - started
    if not isinstance(result, tuple):
        raise RuntimeError(f'Solver failed on {path}.')
    solution, solver = result
    feasible = solution.isFeasible() and math.isfinite(solution.getFitness())
    solution_file = ''
    if feasible:
        target = Path(output) / 'solutions' / (name + '.sol')
        solution.saveToFile(target)
        solution_file = str(target)
    initial = getattr(solver, 'initialFitness', None)
    row = {'instance': path, 'size': size, 'tasks': data.nTasks, 'cpus': data.nCPUs,
           'seed': seed, **parameters, 'status': 'feasible' if feasible else 'infeasible',
           'objective': solution.getFitness() if feasible else '',
           'initial_greedy_objective': initial if initial is not None and math.isfinite(initial) else '',
           'generations': getattr(solver, 'generations', 0),
           'individuals_decoded': getattr(solver, 'numSolutionsConstructed', 0),
           'brkga_seconds': getattr(solver, 'elapsedEvalTime', 0), 'total_solve_seconds': total,
           'time_to_best_seconds': getattr(solver, 'timeToBest', None),
           'solution_file': solution_file, 'error': ''}
    print(f'[finished] {name}: {row["status"]}, objective={row["objective"]}, '
          f'generations={row["generations"]}, total={total:.1f}s', flush=True)
    return row


def run_benchmark(base_config, settings_path):
    settings = json.loads(Path(settings_path).read_text())
    instances = settings['instances']
    parameters = settings['parameters']
    duration = settings['maxExecTime']
    workers = settings['workers']
    seed = settings.get('seed', 42)
    if not isinstance(instances, list) or not instances:
        raise ValueError('instances must be a non-empty list.')
    if not isinstance(workers, int) or isinstance(workers, bool) or workers < 1:
        raise ValueError('workers must be a positive integer.')
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError('seed must be an integer.')
    if not isinstance(duration, (int, float)) or isinstance(duration, bool) or not math.isfinite(duration) or duration <= 0:
        raise ValueError('maxExecTime must be a positive finite number.')
    if set(parameters) != set(PARAMETERS):
        raise ValueError(f'parameters must contain exactly {PARAMETERS}.')
    if any(not isinstance(parameters[n], (int, float)) or isinstance(parameters[n], bool)
           or not math.isfinite(parameters[n]) for n in PARAMETERS):
        raise ValueError('All BRKGA parameters must be finite numbers.')
    if parameters['inheritanceProb'] <= 0.5:
        raise ValueError('inheritanceProb must be greater than 0.5.')
    names = set()
    for spec in instances:
        path = spec['path']
        name = Path(path).stem
        if name in names:
            raise ValueError(f'Instance filenames must have unique stems: {name}')
        names.add(name)
        data = DATParser.parse(path)
        ValidateInputData.validate(data)
        config = copy.deepcopy(base_config)
        config.solver = 'BRKGA'
        config.inputDataFile = path
        config.maxExecTime = duration
        for key in PARAMETERS:
            setattr(config, key, parameters[key])
        ValidateConfig.validate(config)
        count = int(parameters['IndividualsMultiplier'] * data.nTasks)
        elite = int(parameters['eliteProp'] * count)
        mutants = int(parameters['mutantProp'] * count)
        if elite < 1 or elite >= count or elite + mutants > count:
            raise ValueError(f'Invalid population counts for {path}: {count=}, {elite=}, {mutants=}.')

    output = Path(settings['outputDir'])
    if (output / 'runs.csv').exists():
        raise FileExistsError(f'{output}/runs.csv already exists; choose a new outputDir to preserve earlier results.')
    (output / 'solutions').mkdir(parents=True, exist_ok=True)
    (output / 'settings.json').write_text(json.dumps(settings, indent=2) + '\n')
    print(f'Running {len(instances)} instances with {workers} workers; '
          f'BRKGA time limit {duration}s per instance.', flush=True)
    rows = []
    with (output / 'runs.csv').open('w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader(); file.flush()
        with ProcessPoolExecutor(max_workers=workers) as executor:
            futures = {executor.submit(run_instance, base_config, spec, parameters, duration,
                                       seed + i, str(output)): (spec, seed + i)
                       for i, spec in enumerate(instances)}
            for future in as_completed(futures):
                spec, run_seed = futures[future]
                try:
                    row = future.result()
                except Exception as exc:
                    row = {'instance': spec['path'], 'size': spec['size'], 'seed': run_seed,
                           **parameters, 'status': 'error', 'error': str(exc)}
                    print(f'[error] {spec["path"]}: {exc}', flush=True)
                rows.append(row)
                writer.writerow(row); file.flush()
                print(f'[completed {len(rows)}/{len(instances)}]', flush=True)
    size_fields = ['size', 'tasks', 'cpus', 'instances', 'feasible', 'infeasible', 'errors',
                   'mean_objective', 'mean_generations', 'mean_brkga_seconds', 'mean_total_solve_seconds']
    with (output / 'by_size.csv').open('w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=size_fields); writer.writeheader()
        for size in dict.fromkeys(spec['size'] for spec in instances):
            group = [r for r in rows if r['size'] == size]
            completed = [r for r in group if r['status'] != 'error']
            feasible = [r for r in group if r['status'] == 'feasible']
            def mean(key, records):
                return statistics.mean(float(r[key]) for r in records) if records else ''
            writer.writerow({'size': size, 'tasks': completed[0]['tasks'] if completed else '',
                             'cpus': completed[0]['cpus'] if completed else '', 'instances': len(group),
                             'feasible': len(feasible), 'infeasible': sum(r['status']=='infeasible' for r in group),
                             'errors': sum(r['status']=='error' for r in group),
                             'mean_objective': mean('objective', feasible),
                             'mean_generations': mean('generations', completed),
                             'mean_brkga_seconds': mean('brkga_seconds', completed),
                             'mean_total_solve_seconds': mean('total_solve_seconds', completed)})
    from Heuristics.benchmark_plots import write_plots
    write_plots(rows, output)
    print(f'Results saved in {output}/runs.csv and {output}/by_size.csv; '
          f'plots saved in {output}/figures/', flush=True)
    return int(any(r['status'] == 'error' for r in rows))
