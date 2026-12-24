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


# connect algorithm evaluators
AXIOM_MODULES = {
    "GA": GA.ga,
    "PSO": PSO.pso,
    "BWO": BWO.bwo,
}

# benchmark defaults
AXIOM_DEFAULT_BUDGET = 60_000
AXIOM_DEFAULT_RUNS = 10
AXIOM_BASE_SEED = 1000
AXIOM_ENDLESS_GENERATIONS = 10**9

DEFAULT_DATASETS = [
    "data.json",
    "data-100.json",
    "data-experiment.json",
    "data-1000.json",
]


class AxiomStop(Exception):
    pass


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

    def __call__(self, assignment, data):
        result = evaluate(assignment, data)
        self.evaluations += 1

        if result["F"] < self.best_f:
            self.best_f = result["F"]
            self.best_assignment = list(assignment)
            self.last_improvement = self.evaluations

        if self.evaluations % SIZE == 0:
            self.history.append(self.best_f)

        if self.evaluations >= self.budget:
            self.stopped = "budget used"
            raise AxiomStop()

        if (
            self.patience is not None
            and self.patience > 0
            and self.evaluations - self.last_improvement >= self.patience
        ):
            self.stopped = "stalled"
            raise AxiomStop()

        return result


def run_once(name, data, seed, budget, patience):
    if name not in AXIOM_MODULES or name not in RUNNERS:
        raise ValueError(f"Unknown algorithm: {name}")

    module = AXIOM_MODULES[name]
    watcher = KageWatcher(budget, patience)

    random.seed(seed)
    original_evaluator = module.evaluate
    module.evaluate = watcher

    start = time.process_time()

    try:
        RUNNERS[name](data, AXIOM_ENDLESS_GENERATIONS, seed)

    except AxiomStop:
        pass

    finally:
        module.evaluate = original_evaluator

    cpu_seconds = round(time.process_time() - start, 2)
    best = watcher.best_assignment

    if best is None:
        raise RuntimeError(
            f"{name} completed without evaluating any candidates."
        )

    result = evaluate(best, data)

    return {
        "seed": seed,
        "bestAssignment": best,
        **result,
        "feasible": axiom_is_feasible(best, data),
        "evaluations": watcher.evaluations,
        "stopped": watcher.stopped,
        "cpuSeconds": cpu_seconds,
        "history": watcher.history,
    }


def summarize(runs):
    if not runs:
        raise ValueError("Cannot summarize an empty run list.")

    fitness_values = [run["F"] for run in runs]
    raw_values = [run["f"] for run in runs]
    best_run = min(runs, key=lambda run: run["F"])

    return {
        "runs": len(runs),
        "feasibleRuns": sum(
            run["feasible"] for run in runs
        ),
        "meanF": statistics.mean(fitness_values),
        "stdF": (
            statistics.stdev(fitness_values)
            if len(runs) > 1
            else 0.0
        ),
        "bestF": min(fitness_values),
        "worstF": max(fitness_values),
        "meanRawF": statistics.mean(raw_values),
        "meanEvaluations": statistics.mean(
            run["evaluations"] for run in runs
        ),
        "meanCpuSeconds": statistics.mean(
            run["cpuSeconds"] for run in runs
        ),
        "bestSeed": best_run["seed"],
        "bestAssignment": best_run["bestAssignment"],
    }


def kage_pick_data(requested):
    if requested:
        return requested

    return [
        name
        for name in DEFAULT_DATASETS
        if (FOLDER / name).is_file()
    ]


def auto_run(dataset_names, runs, budget, patience):
    seeds = [
        AXIOM_BASE_SEED + index
        for index in range(runs)
    ]

    report = {
        "settings": {
            "runs": runs,
            "budget": budget,
            "patience": patience,
            "seeds": seeds,
        },
        "datasets": {},
    }

    for dataset in dataset_names:
        data = load_data(dataset)
        dataset_report = {}

        for name in RUNNERS:
            print(
                f"running {dataset} / {name}: {runs} runs ...",
                flush=True,
            )

            all_runs = [
                run_once(name, data, seed, budget, patience)
                for seed in seeds
            ]

            dataset_report[name] = {
                "summary": summarize(all_runs),
                "runs": all_runs,
            }

        report["datasets"][dataset] = dataset_report

        display_dataset(dataset, data, dataset_report)

    return report


def display_dataset(dataset, data, dataset_report):
    summaries = {
        name: entry["summary"]
        for name, entry in dataset_report.items()
    }

    if not summaries:
        print(f"No algorithm results available for {dataset}.")
        return

    best_mean = min(
        summary["meanF"]
        for summary in summaries.values()
    )

    winners = [
        name
        for name, summary in summaries.items()
        if summary["meanF"] == best_mean
    ]

    print()
    print(
        f"RYU ANSWERS: {dataset}  "
        f"(lambda = {data['penalty']})"
    )

    print(
        f"  {'algo':<4} {'mean F':>12} {'std':>9} "
        f"{'best F':>12} {'worst F':>12} {'mean f':>12} "
        f"{'feasible':>9} {'evals':>8} {'cpu s':>7}"
    )

    for name, summary in summaries.items():
        feasible = (
            f"{summary['feasibleRuns']}/{summary['runs']}"
        )

        print(
            f"  {name:<4} "
            f"{summary['meanF']:>12.2f} "
            f"{summary['stdF']:>9.2f} "
            f"{summary['bestF']:>12.2f} "
            f"{summary['worstF']:>12.2f} "
            f"{summary['meanRawF']:>12.2f} "
            f"{feasible:>9} "
            f"{summary['meanEvaluations']:>8.0f} "
            f"{summary['meanCpuSeconds']:>7.1f}"
        )

    print(f"  best mean : {', '.join(winners)}")
    print(flush=True)


def kage_parse_args():
    parser = argparse.ArgumentParser(
        description="Compare GA, PSO and BWO over several seeded runs."
    )

    parser.add_argument(
        "datasets",
        nargs="*",
        help="data files in the main folder (default: every one found)",
    )

    parser.add_argument(
        "--runs",
        type=int,
        default=AXIOM_DEFAULT_RUNS,
        help="seeded runs per algorithm",
    )

    parser.add_argument(
        "--budget",
        type=int,
        default=AXIOM_DEFAULT_BUDGET,
        help="evaluations per run",
    )

    parser.add_argument(
        "--patience",
        type=int,
        default=None,
        help="stop after evaluations without improvement",
    )

    args = parser.parse_args()

    if args.runs < 1 or args.budget < 1:
        parser.error("--runs and --budget must be at least 1")

    if args.patience is not None and args.patience < 1:
        parser.error("--patience must be at least 1")

    return args


def main():
    args = kage_parse_args()
    datasets = kage_pick_data(args.datasets)

    if not datasets:
        sys.exit(
            "no data files found. Run this first: python3 generate_data.py"
        )

    results = auto_run(
        datasets,
        args.runs,
        args.budget,
        args.patience,
    )

    output_path = FOLDER / "results-auto.json"
    output_path.write_text(
        json.dumps(results, indent=2),
        encoding="utf-8",
    )

    print("saved results-auto.json")


if __name__ == "__main__":
    main()
