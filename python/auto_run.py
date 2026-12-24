import argparse
import json
import math
import random
import statistics
import sys
import time

import BWO.bwo
import GA.ga
import PSO.pso
from evaluator import cloud_task_count, evaluate, mean_time
from index import FOLDER, RUNNERS, SIZE, load_data

# each algorithm module looks up `evaluate` by name, so swapping it there lets us watch every score
AXIOM_MODULES = {"GA": GA.ga, "PSO": PSO.pso, "BWO": BWO.bwo}

# same budget, seeds and stopping rule for every algorithm, as the handbook asks
AXIOM_DEFAULT_BUDGET = 60_000
AXIOM_DEFAULT_RUNS = 10
AXIOM_BASE_SEED = 1000

# big enough that only the watcher ends a run
AXIOM_ENDLESS_GENERATIONS = 10**9

DEFAULT_DATASETS = ["data.json", "data-100.json", "data-experiment.json", "data-1000.json"]


class AxiomStop(Exception):
    pass


# explicit check of both hard constraints, not just V == 0
def axiom_is_feasible(assignment, data):

    time_ok = mean_time(assignment, data) <= data["maxMeanTime"]
    cloud_ok = cloud_task_count(assignment) <= data["maxCloudTasks"]

    return time_ok and cloud_ok


class KageWatcher:

    def __init__(self, budget, patience):
        self.budget = budget
        self.patience = patience
        self.evaluations = 0
        self.last_improvement = 0
        self.best_f = math.inf
        self.best_assignment = None
        self.history = []
        self.stopped = None

    # same signature as evaluator.evaluate, so the algorithms can't tell the difference
    def __call__(self, assignment, data):

        result = evaluate(assignment, data)
        self.evaluations += 1

        if result["F"] < self.best_f:
            self.best_f = result["F"]
            self.best_assignment = list(assignment)
            self.last_improvement = self.evaluations

        # one history point per population's worth of evaluations
        if self.evaluations % SIZE == 0:
            self.history.append(self.best_f)

        if self.evaluations >= self.budget:
            self.stopped = "budget used"
            raise AxiomStop()

        if self.patience and self.evaluations - self.last_improvement >= self.patience:
            self.stopped = "stalled"
            raise AxiomStop()

        return result


def run_once_ryu(name, data, seed, budget, patience):

    module = AXIOM_MODULES[name]
    watcher = KageWatcher(budget, patience)

    # GA and PSO draw from the global `random`, BWO gets the seed passed in
    random.seed(seed)

    module.evaluate = watcher
    # cpu time of this process only, so sleep and other programs don't count
    start = time.process_time()

    try:
        RUNNERS[name](data, AXIOM_ENDLESS_GENERATIONS, seed)
    except AxiomStop:
        pass
    finally:
        # always put the real evaluator back
        module.evaluate = evaluate

    cpu_seconds = round(time.process_time() - start, 2)
    best = watcher.best_assignment

    return {
        "seed": seed,
        "bestAssignment": best,
        **evaluate(best, data),
        "feasible": axiom_is_feasible(best, data),
        "evaluations": watcher.evaluations,
        "stopped": watcher.stopped,
        "cpuSeconds": cpu_seconds,
        "history": watcher.history,
    }


def summarize_komi(runs):

    F_values = [run["F"] for run in runs]
    f_values = [run["f"] for run in runs]
    best_run = min(runs, key=lambda run: run["F"])

    return {
        "runs": len(runs),
        "feasibleRuns": sum(1 for run in runs if run["feasible"]),
        "meanF": statistics.mean(F_values),
        "stdF": statistics.stdev(F_values) if len(runs) > 1 else 0.0,
        "bestF": min(F_values),
        "worstF": max(F_values),
        "meanRawF": statistics.mean(f_values),
        "meanEvaluations": statistics.mean(run["evaluations"] for run in runs),
        "meanCpuSeconds": statistics.mean(run["cpuSeconds"] for run in runs),
        "bestSeed": best_run["seed"],
        "bestAssignment": best_run["bestAssignment"],
    }


def kage_pick_datasets(requested):

    if requested:
        return requested

    # only the data files that actually exist
    found = []

    for name in DEFAULT_DATASETS:
        if (FOLDER / name).exists():
            found.append(name)

    return found


def auto_run_ryu(dataset_names, runs, budget, patience):

    # the same seeds for every algorithm and dataset
    seeds = [AXIOM_BASE_SEED + i for i in range(runs)]

    report = {
        "settings": {"runs": runs, "budget": budget, "patience": patience, "seeds": seeds},
        "datasets": {},
    }

    for dataset in dataset_names:

        data = load_data(dataset)
        dataset_report = {}

        for name in RUNNERS:

            print(f"running {dataset} / {name}: {runs} runs ...", flush=True)

            all_runs = []

            for seed in seeds:
                all_runs.append(run_once_ryu(name, data, seed, budget, patience))

            dataset_report[name] = {"summary": summarize_komi(all_runs), "runs": all_runs}

        report["datasets"][dataset] = dataset_report

        display_dataset_komi(dataset, data, dataset_report)

    return report


def display_dataset_komi(dataset, data, dataset_report):

    summaries = {name: entry["summary"] for name, entry in dataset_report.items()}
    best_mean = min(summary["meanF"] for summary in summaries.values())

    # more than one name means a tie
    winners = []

    for name, summary in summaries.items():
        if summary["meanF"] == best_mean:
            winners.append(name)

    print()
    print(f"RYU ANSWERS: {dataset}  (lambda = {data['penalty']})")
    print(f"  {'algo':<4} {'mean F':>12} {'std':>9} {'best F':>12} {'worst F':>12} {'mean f':>12} {'feasible':>9} {'evals':>8} {'cpu s':>7}")

    for name, summary in summaries.items():

        feasible = f"{summary['feasibleRuns']}/{summary['runs']}"

        print(f"  {name:<4} {summary['meanF']:>12.2f} {summary['stdF']:>9.2f} {summary['bestF']:>12.2f} "
              f"{summary['worstF']:>12.2f} {summary['meanRawF']:>12.2f} {feasible:>9} "
              f"{summary['meanEvaluations']:>8.0f} {summary['meanCpuSeconds']:>7.1f}")

    print(f"  best mean : {', '.join(winners)}")
    print(flush=True)


def kage_parse_args():

    parser = argparse.ArgumentParser(description="Compare GA, PSO and BWO over several seeded runs.")
    parser.add_argument("datasets", nargs="*", help="data files in the main folder (default: every one found)")
    parser.add_argument("--runs", type=int, default=AXIOM_DEFAULT_RUNS, help="seeded runs per algorithm")
    parser.add_argument("--budget", type=int, default=AXIOM_DEFAULT_BUDGET, help="evaluations per run")
    parser.add_argument("--patience", type=int, default=None,
                        help="also stop a run after this many evaluations without improvement")

    args = parser.parse_args()

    if args.runs < 1 or args.budget < 1:
        sys.exit("--runs and --budget must be at least 1")

    return args


if __name__ == "__main__":

    args = kage_parse_args()
    datasets = kage_pick_datasets(args.datasets)

    if not datasets:
        sys.exit("no data files found. Run this first: python3 generate_data.py")

    auto_results = auto_run_ryu(datasets, args.runs, args.budget, args.patience)

    (FOLDER / "results-auto.json").write_text(json.dumps(auto_results, indent=2))
    print("saved results-auto.json")
