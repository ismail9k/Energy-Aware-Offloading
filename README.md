# P08 | Energy-Aware Task Offloading 

These projects use three different optimization algorithms: genetic algorithm, PSO, and Black Widow algorithm for optimizing task efficiency, locally on edge or on compute cloud. 

Run all commands from the main folder. JS needs no packages; the Python BWO needs numpy.

## JS
This is the algorithm implementations in JavaScript. Then we mapped them to Python.

```bash
node js/index.js
```

## Python
This is where the Python implementation lives, and we used this for our evaluation and running scripts.

The Python BWO uses numpy (`pip install numpy`).

To generate test data (`data-100.json`, `data-experiment.json` with 300 tasks, `data-1000.json`). It uses a recorded seed, which is saved in each file, so the files come out the same every time:

```bash
python3 generate_data.py
```

Quick look: run all three algorithms once for 100 generations on one data file (default `data-100.json`, seed 0) and save `results.json`:

```bash
python3 python/index.py
python3 python/index.py data-1000.json
```

Comparison for the report: give every algorithm the same evaluation budget and the same run seeds, check feasibility explicitly, and save `results-auto.json` with a summary (mean / std / best / worst F, mean raw f, feasible runs, mean CPU seconds) plus every run's seed, best assignment and convergence history. It works by wrapping `evaluate`, so the algorithm files are not changed:

```bash
python3 python/auto_run.py                       # every data file found, 10 runs, 60,000 evaluations each
python3 python/auto_run.py data-100.json --runs 30 --budget 100000
python3 python/auto_run.py --patience 30000      # also stop a run early after 30,000 evaluations without improvement
```

To run the parameter-tuning experiments on `data-experiment.json` (saves `tuning_results.json` and `experiment_results.log`):

```bash
python3 experiment.py
```
