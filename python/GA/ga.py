import random

from evaluator import evaluate
from utils import random_tier


# generate one chromosome
def random_chromosome(num_tasks):
    chromosome = []
    for _ in range(num_tasks):
        chromosome.append(random.randint(1, 3))
    return chromosome


# generate population of chromosomes
def create_population(population_size, num_tasks):
    population = []
    for _ in range(population_size):
        population.append(random_chromosome(num_tasks))
    return population


# select one chromosome form poulation
def tournament_selection(population, scores, tournament_size):
    selected = []
    for _ in range(tournament_size):
        random_index = random.randrange(len(population))
        selected.append({"chromosome": population[random_index], "score": scores[random_index]})
    return min(selected, key=lambda candidate: candidate["score"])["chromosome"]


# we will use single point crossover,
# mabe later we could introudce two points crossover
def crossover(parent_a, parent_b, points=1):
    crossover_point = random.randrange(1, len(parent_a))
    child_a = parent_a[:crossover_point] + parent_b[crossover_point:]
    child_b = parent_b[:crossover_point] + parent_a[crossover_point:]
    return child_a, child_b


def mutate(chromosome, mutation_rate):
    mutated = []
    for tier in chromosome:
        should_mutate = random.random() < mutation_rate
        mutated.append(random_tier() if should_mutate else tier)
    return mutated


def run_ga(data, population_size, max_generations, tournament_size, mutation_rate):
    population = create_population(population_size, len(data["workloads"]))
    history = []

    for _ in range(max_generations):
        scores = [evaluate(chromosome, data)["F"] for chromosome in population]
        best_index = scores.index(min(scores))
        history.append(scores[best_index])

        # elitism
        new_population = [population[best_index]]

        while len(new_population) < population_size:
            # selection
            parent_a = tournament_selection(population, scores, tournament_size)
            parent_b = tournament_selection(population, scores, tournament_size)
            # crossover
            child_a, child_b = crossover(parent_a, parent_b)
            # mutation
            new_population.append(mutate(child_a, mutation_rate))
            if len(new_population) < population_size:
                new_population.append(mutate(child_b, mutation_rate))

        population = new_population

    final_scores = [evaluate(chromosome, data)["F"] for chromosome in population]
    best_index = final_scores.index(min(final_scores))
    history.append(final_scores[best_index])

    best_assignment = population[best_index]
    return {"bestAssignment": best_assignment, **evaluate(best_assignment, data), "history": history}
