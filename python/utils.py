import math
import random


def random_tier():
    return random.randint(1, 3)


def random_assignment(num_tasks):
    return [random_tier() for _ in range(num_tasks)]


def get_tier(assignment, data, task_index):
    return data["tiers"][str(assignment[task_index])]


def normalize_clipping(position):
    return max(1, min(math.floor(position + 0.5), 3))


def sort_by_fitness(widows):
    return sorted(widows, key=lambda widow: widow["fitness"])


def shuffle(items):
    return random.sample(items, len(items))
