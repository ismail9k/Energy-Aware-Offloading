import math
import random


def random_tier():
    return math.floor(random.random() * 3) + 1


def random_assignment(num_tasks):
    return [random_tier() for _ in range(num_tasks)]


def get_tier(assignment, data, task_index):
    return data["tiers"][str(assignment[task_index])]


def normalize_clipping(position):
    return max(1, min(math.floor(position + 0.5), 3))


def sort_by_fitness(widows):
    return sorted(widows, key=lambda widow: widow["fitness"])


def shuffle(items):
    shuffled = items.copy()
    for i in range(len(shuffled) - 1, 0, -1):
        j = math.floor(random.random() * (i + 1))
        shuffled[i], shuffled[j] = shuffled[j], shuffled[i]
    return shuffled
