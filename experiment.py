import itertools
import json
import logging
import random
import sys
import time
from pathlib import Path

FOLDER = Path(__file__).parent
sys.path.insert(0, str(FOLDER / "python"))

from GA.ga import run_ga
from PSO.pso import run_pso
from BWO.bwo import run_bwo

POPULATION_SIZE = 100
ITERATIONS = 500
NUM_SEEDS = 10

# BWO makes about one child per task by default, too slow for 300 tasks
BWO_CHILDREN_PER_PAIR = 4

data = json.loads((FOLDER / "data-experiment.json").read_text())
num_tasks = len(data["workloads"])

settings = {
    "GA": {
        "mutation_rate": [0.5 / num_tasks, 1 / num_tasks, 2 / num_tasks],
        "tournament_size": [5, 10, 20],
    },
    "PSO": {
        "inertia": [0.1, 0.5, 0.9],
        "cognitive_weight": [0.5, 1.5, 2.0],
        "social_weight": [0.5, 1.5, 2.0],
    },
    "BWO": {
        "procreation_rate": [0.1, 0.5, 0.9],
        "cannibalism_rate": [0.1, 0.5, 0.9],
        "mutation_rate": [0.1, 0.5, 0.9],
    },
}


def run_algorithm(algorithm, parameters, seed):
    if algorithm == "GA":
        return run_ga(
            data,
            population_size=POPULATION_SIZE,
            max_generations=ITERATIONS,
            **parameters,
        )

    if algorithm == "PSO":
        return run_pso(
            data,
            swarm_size=POPULATION_SIZE,
            max_iterations=ITERATIONS,
            max_velocity=1,
            **parameters,
        )

    if algorithm == "BWO":
        return run_bwo(
            data,
            population_size=POPULATION_SIZE,
            max_generations=ITERATIONS,
            children_per_pair=BWO_CHILDREN_PER_PAIR,
            # BWO uses its own numpy generator, so random.seed alone does not reach it
            seed=seed,
            **parameters,
        )

    raise ValueError(f"Unknown algorithm: {algorithm}")


def run_experiment(algorithm, parameters, seed):
    random.seed(seed)

    start = time.perf_counter()
    result = run_algorithm(algorithm, parameters, seed)
    runtime = time.perf_counter() - start

    row = {
        "algorithm": algorithm,
        "parameters": parameters,
        "seed": seed,
        "f": result["f"],
        "V": result["V"],
        "F": result["F"],
        "feasible": result["V"] == 0,
        "runtime": runtime,
    }

    logging.info(row)

    row["history"] = result["history"]
    return row


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(FOLDER / "experiment_results.log", mode="w"),
        ],
    )

    rows = []

    for algorithm, config in settings.items():
        #  Generate all combinations of parameter values
        for values in itertools.product(*config.values()):
            parameters = dict(zip(config.keys(), values))

            for seed in range(NUM_SEEDS):
                rows.append(run_experiment(algorithm, parameters, seed))

    (FOLDER / "tuning_results.json").write_text(
        json.dumps(rows, indent=2)
    )
