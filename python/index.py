import json
import random
import sys
from pathlib import Path

from GA.ga import run_ga
from PSO.pso import run_pso
from BWO.bwo import run_bwo

FOLDER = Path(__file__).parent.parent

SIZE = 300
ITERATIONS = 100
DEFAULT_DATA = "data-100.json"
SEED = 0

# a fixed child count keeps BWO's evaluations per generation close to GA and PSO
BWO_CHILDREN_PER_PAIR = 4


def load_data(name):
    path = FOLDER / name
    if not path.exists():
        sys.exit(f"{name} not found. Run this first: python3 generate_data.py")
    return json.loads(path.read_text())


# one place for every algorithm's settings, also used by auto_run.py
# GA and PSO use the global `random`, so the caller seeds that; BWO takes its own seed
RUNNERS = {
    "GA": lambda data, generations, seed=None: run_ga(
        data,
        population_size=SIZE,
        max_generations=generations,
        tournament_size=10,
        mutation_rate=1 / len(data["workloads"]),
    ),
    "PSO": lambda data, generations, seed=None: run_pso(
        data,
        swarm_size=SIZE,
        max_iterations=generations,
        inertia=0.5,
        cognitive_weight=1.5,
        social_weight=1.5,
        max_velocity=0.5,
    ),
    "BWO": lambda data, generations, seed=None: run_bwo(
        data,
        population_size=SIZE,
        max_generations=generations,
        procreation_rate=0.5,
        cannibalism_rate=0.5,
        mutation_rate=1 / len(data["workloads"]),
        children_per_pair=BWO_CHILDREN_PER_PAIR,
        seed=seed,
    ),
}


def run_all(data, generations, seed=SEED):
    results = {}
    for name, run in RUNNERS.items():
        # same seed for every algorithm so the run can be repeated
        random.seed(seed)
        results[name] = run(data, generations, seed)
    return results


if __name__ == "__main__":
    data_name = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DATA
    data = load_data(data_name)

    result = run_all(data, ITERATIONS)

    print(json.dumps(result, indent=2))
    (FOLDER / "results.json").write_text(json.dumps(result, indent=2))
