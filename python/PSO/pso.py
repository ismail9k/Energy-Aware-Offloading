import random

from evaluator import evaluate
from utils import normalize_clipping


def update_velocity(velocity, position, p_best, g_best, options):
    inertia = options["inertia"]
    cognitive_weight = options["cognitive_weight"]
    social_weight = options["social_weight"]
    max_velocity = options["max_velocity"]
    random1 = options["random1"]
    random2 = options["random2"]

    new_velocity = []
    for i, v in enumerate(velocity):
        inertia_component = inertia * v
        cognitive_component = cognitive_weight * random1[i] * (p_best[i] - position[i])
        social_component = social_weight * random2[i] * (g_best[i] - position[i])
        total = inertia_component + cognitive_component + social_component
        new_velocity.append(max(-max_velocity, min(total, max_velocity)))

    return new_velocity


def update_position(position, velocity):
    new_position = [max(0.5, min(p + v, 3.5)) for p, v in zip(position, velocity)]
    return new_position


def random_list(num_tasks):
    return [random.random() for _ in range(num_tasks)]


def run_pso(data, swarm_size, max_iterations, inertia, cognitive_weight, social_weight, max_velocity):
    num_tasks = len(data["workloads"])

    def score(position):
        return evaluate([normalize_clipping(p) for p in position], data)["F"]

    swarm = []
    for _ in range(swarm_size):
        position = [random.uniform(0.5, 3.5) for _ in range(num_tasks)]
        swarm.append({
            "position": position,
            "velocity": [0] * num_tasks,
            "p_best": position,
            "p_best_score": score(position),
        })

    best_particle = min(swarm, key=lambda particle: particle["p_best_score"])
    g_best = best_particle["p_best"]
    g_best_score = best_particle["p_best_score"]
    history = [g_best_score]

    for _ in range(max_iterations):
        for particle in swarm:
            particle["velocity"] = update_velocity(particle["velocity"], particle["position"], particle["p_best"], g_best, {
                "inertia": inertia,
                "cognitive_weight": cognitive_weight,
                "social_weight": social_weight,
                "max_velocity": max_velocity,
                "random1": random_list(num_tasks),
                "random2": random_list(num_tasks),
            })
            particle["position"] = update_position(particle["position"], particle["velocity"])

            new_score = score(particle["position"])
            if new_score < particle["p_best_score"]:
                particle["p_best"] = particle["position"]
                particle["p_best_score"] = new_score
            if new_score < g_best_score:
                g_best = particle["position"]
                g_best_score = new_score
        history.append(g_best_score)

    best_assignment = [normalize_clipping(p) for p in g_best]
    return {"bestAssignment": best_assignment, **evaluate(best_assignment, data), "history": history}
