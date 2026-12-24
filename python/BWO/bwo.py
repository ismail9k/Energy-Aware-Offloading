import math
import random

from evaluator import evaluate
from utils import random_assignment, random_tier, normalize_clipping, sort_by_fitness, shuffle


def procreate(parent1, parent2):
    child1 = []
    child2 = []
    for i in range(len(parent1)):
        alpha = random.random()
        child1.append(normalize_clipping(alpha * parent1[i] + (1 - alpha) * parent2[i]))
        child2.append(normalize_clipping(alpha * parent2[i] + (1 - alpha) * parent1[i]))
    return child1, child2


def cannibalize(children, cannibalism_rate):
    # Best(H, max(1,ceil((1−CR)·|H|)))
    num_survivors = max(1, math.ceil((1 - cannibalism_rate) * len(children)))
    return sorted(children, key=lambda child: child["fitness"])[:num_survivors]


def mutate(assignment):
    mutated = assignment.copy()
    i = random.randrange(len(mutated))
    if random.random() < 0.5:
        j = random.randrange(len(mutated))
        mutated[i], mutated[j] = mutated[j], mutated[i]
    else:
        mutated[i] = random_tier()
    return mutated


def run_bwo(data, population_size, max_generations, procreation_rate, cannibalism_rate, mutation_rate):
    def create_widow(assignment):
        return {"assignment": assignment, "fitness": evaluate(assignment, data)["F"]}

    # RandomWidows(N, bounds); Evaluate(P)
    population = sort_by_fitness(
        [create_widow(random_assignment(len(data["workloads"]))) for _ in range(population_size)]
    )
    history = [population[0]["fitness"]]

    for _ in range(max_generations):
        # SortByObjective(P)
        population = sort_by_fitness(population)
        # elitism - Copy(Best(P, 2))
        candidates = population[:2]

        # Shuffle(Top(P, ceil(PP·N)))
        parents = shuffle(population[:math.ceil(procreation_rate * population_size)])
        children = []

        for i in range(0, len(parents) - 1, 2):
            # Procreate(a,b)
            parent1, parent2 = parents[i], parents[i + 1]
            children.extend(create_widow(child) for child in procreate(parent1["assignment"], parent2["assignment"]))
            candidates.append(parent1 if parent1["fitness"] <= parent2["fitness"] else parent2)

        # cannibalism
        candidates.extend(cannibalize(children, cannibalism_rate))

        # mutation
        num_mutations = math.floor(mutation_rate * len(candidates) + 0.5)
        for _ in range(num_mutations):
            widow = random.choice(candidates)
            candidates.append(create_widow(mutate(widow["assignment"])))

        # Best(P,3);
        candidates.extend(population[:3])

        # RefillIfNeeded(C,N)
        while len(candidates) < population_size:
            candidates.append(create_widow(random_assignment(len(data["workloads"]))))

        population = sort_by_fitness(candidates)[:population_size]
        history.append(population[0]["fitness"])

    best_assignment = population[0]["assignment"]
    return {"bestAssignment": best_assignment, **evaluate(best_assignment, data), "history": history}
