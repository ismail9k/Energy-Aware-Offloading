import json
import math
import random
from pathlib import Path

FOLDER = Path(__file__).parent
DATA_ITEMS = 300

def generate_data(num_tasks, tiers):
    workloads = [random.randint(1, 30) for _ in range(num_tasks)]
    max_cloud_tasks = max(1, math.floor(num_tasks * 0.2 + 0.5))

    largest_first = sorted(range(num_tasks), key=lambda i: -workloads[i])
    reference = [2] * num_tasks
    for i in largest_first[:max_cloud_tasks]:
        reference[i] = 3

    total_time = 0
    for workload, tier_number in zip(workloads, reference):
        tier = tiers[str(tier_number)]
        total_time += workload / tier["speed"] + tier["communicationDelay"]
    max_mean_time = total_time / num_tasks * 1.10 

    return {
        "workloads": workloads,
        "tiers": tiers,
        "maxMeanTime": max_mean_time,
        "maxCloudTasks": max_cloud_tasks,
        "penalty": 10000,
    }


if __name__ == "__main__":
    small_data = json.loads((FOLDER / "data.json").read_text())
    data = generate_data(DATA_ITEMS, small_data["tiers"])
    (FOLDER / "data-experiment.json").write_text(json.dumps(data, indent=2))
