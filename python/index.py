import json
from pathlib import Path

from GA.ga import run_ga
from PSO.pso import run_pso
from BWO.bwo import run_bwo

FOLDER = Path(__file__).parent.parent

data = json.loads((FOLDER / "data.json").read_text())

SIZE = 300
ITERATIONS = 100

result_ga = run_ga(
    data,
    population_size=SIZE,
    max_generations=ITERATIONS,
    tournament_size=10,
    mutation_rate=1 / len(data["workloads"]),
)

result_pso = run_pso(
    data,
    swarm_size=SIZE,
    max_iterations=ITERATIONS,
    inertia=0.5,
    cognitive_weight=1.5,
    social_weight=1.5,
    max_velocity=0.5,
)

result_bwo = run_bwo(
    data,
    population_size=SIZE,
    max_generations=ITERATIONS,
    procreation_rate=0.5,
    cannibalism_rate=0.5,
    mutation_rate=1 / len(data["workloads"]),
)

result = {
    "GA": result_ga,
    "PSO": result_pso,
    "BWO": result_bwo,
}

(FOLDER / "results.json").write_text(json.dumps(result, indent=2))
