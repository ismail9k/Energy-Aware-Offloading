import json
import math
import random
from pathlib import Path

FOLDER = Path(__file__).parent

# recorded seed, so every data file can be rebuilt exactly
SEED = 42


def generate_data(num_tasks, tiers):
    workloads = [random.randint(1, 30) for _ in range(num_tasks)]
    max_cloud_tasks = max(1, math.floor(num_tasks * 0.2 + 0.5))

    # Reference assignment: the largest tasks go to the cloud, the rest to the edge.
    # It meets both limits, so a feasible solution always exists.
    largest_first = sorted(range(num_tasks), key=lambda i: -workloads[i])
    reference = [2] * num_tasks
    for i in largest_first[:max_cloud_tasks]:
        reference[i] = 3

    total_time = 0
    for workload, tier_number in zip(workloads, reference):
        tier = tiers[str(tier_number)]  # JSON keys are text
        total_time += workload / tier["speed"] + tier["communicationDelay"]
    max_mean_time = total_time / num_tasks * 1.02

    return {
        "workloads": workloads,
        "tiers": tiers,
        "maxMeanTime": max_mean_time,
        "maxCloudTasks": max_cloud_tasks,
        "penalty": 100000,
    }


if __name__ == "__main__":
    small_data = json.loads((FOLDER / "data.json").read_text())
    for num_tasks in [100, 1000]:
        # one seed per size, so each file does not depend on the others
        seed = SEED + num_tasks
        random.seed(seed)
        data = generate_data(num_tasks, small_data["tiers"])
        data["seed"] = seed
        (FOLDER / f"data-{num_tasks}.json").write_text(json.dumps(data, indent=2))
