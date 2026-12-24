from ctypes.wintypes import SIZE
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

POPULATION_SIZE = 300
ITERATIONS = 100
DATASET = "data-experiment.json"
NUM_SEEDS = 10

data = json.loads((FOLDER / DATASET).read_text())

def run_experiment(callback):
    start = time.perf_counter()
    result = callback()
    runtime = time.perf_counter() - start
    return result, runtime


def run_ga_experiment(data):
    return run_experiment(lambda: run_ga(
        data,
        population_size=POPULATION_SIZE,
        max_generations=ITERATIONS,
        tournament_size=10,
        mutation_rate=1 / len(data["workloads"]),
    ))


def run_pso_experiment(data):
    return run_experiment(lambda: run_pso(
        data,
        swarm_size=POPULATION_SIZE,
        max_iterations=ITERATIONS,
        inertia=0.5,
        cognitive_weight=1.5,
        social_weight=1.5,
        max_velocity=0.5,
    ))


def run_bwo_experiment(data):
    return run_experiment(lambda: run_bwo(
        data,
        population_size=POPULATION_SIZE,
        max_generations=ITERATIONS,
        procreation_rate=0.5,
        cannibalism_rate=0.5,
        mutation_rate=0.4,
    ))


ALGORITHMS = {
    "GA": run_ga_experiment,
    "PSO": run_pso_experiment,
    "BWO": run_bwo_experiment,
}

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(FOLDER / "experiment_results.log", mode="w"),
    ],
)

for algorithm, run_algorithm in ALGORITHMS.items():
    for seed in range(NUM_SEEDS):
        random.seed(seed)
        result, runtime = run_algorithm(data)
        row = {
            "algorithm": algorithm,
            "seed": seed,
            "f": result["f"],
            "V": result["V"],
            "F": result["F"],
            "feasible": result["V"] == 0,
            "runtime": runtime,
        }
        logging.info(row)
