from utils import get_tier

"""
Tiers:
1. Local
2. Edge
3. Cloud

symbols in data.json:
w = workloads, epsilon = energyPerUnit, kappa = communicationEnergy,
s = speed, c = communicationDelay,
T_max = maxMeanTime, K_c = maxCloudTasks, lambda = penalty
"""


# P08.1
def task_energy(assignment, data, task_index):
    tier = get_tier(assignment, data, task_index)
    return tier["energyPerUnit"] * data["workloads"][task_index] + tier["communicationEnergy"]


# P08.2-1
def response_time(assignment, data, task_index):
    tier = get_tier(assignment, data, task_index)
    return data["workloads"][task_index] / tier["speed"] + tier["communicationDelay"]


# P08.2-2
def mean_time(assignment, data):
    total_time = sum(response_time(assignment, data, i) for i in range(len(data["workloads"])))
    return total_time / len(data["workloads"])


# P08.3
def cloud_task_count(assignment):
    return sum(1 if tier == 3 else 0 for tier in assignment)


# P08.4:
def total_energy(assignment, data):
    return sum(task_energy(assignment, data, i) for i in range(len(data["workloads"])))


# P08.6
def violation(assignment, data):
    time_excess = max(0, mean_time(assignment, data) / data["maxMeanTime"] - 1)
    cloud_excess = max(0, cloud_task_count(assignment) / data["maxCloudTasks"] - 1)
    return time_excess + cloud_excess


# P08.7
# Fitness function
def evaluate(assignment, data):
    f = total_energy(assignment, data)
    V = violation(assignment, data)
    return {"f": f, "V": V, "F": f + data["penalty"] * V}
