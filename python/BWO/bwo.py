import numpy as np
from evaluator import evaluate

def axiom_decode(candidate_matrix):
    """Convert candidates into integer assignments."""
    return np.clip(np.floor(candidate_matrix + 0.5), 1, 3).astype(int)

def kage_start_population(problem_dimension, population_size, random_generator):
    """Generate the starting population."""
    return random_generator.integers(
        1, 4, size=(population_size, problem_dimension)
    )

def evaluate_komi(candidate_matrix, data):
    """Evaluate all candidates."""
    fitness_values = []
    for candidate in candidate_matrix:
        fitness_values.append(evaluate(candidate.tolist(), data)["F"])
    return np.array(fitness_values)

def run_bwo(
    data,
    population_size,
    max_generations,
    procreation_rate,
    cannibalism_rate,
    mutation_rate,
    children_per_pair=None,
    children_fraction=1.0,
    seed=None,
):
    rng = np.random.default_rng(seed)
    n = len(data["workloads"])
    # create population
    X = kage_start_population(n, population_size, rng)
    F = evaluate_komi(X, data)
    # calculate population sizes
    nr = max(int(population_size * procreation_rate), 2)
    nm = int(population_size * mutation_rate)
    # calculate survival rate
    keep_rate = 1.0 - cannibalism_rate
    # calculate children per pair
    if children_per_pair is None:
        n_children = max(round(children_fraction * n), 2)
    else:
        n_children = max(children_per_pair, 2)
    half = max(int(n_children / 2), 1)
    # save best solution
    best_idx = np.argmin(F)
    best_x = X[best_idx].copy()
    best_f = F[best_idx]
    history = [float(best_f)]
    for generation in range(max_generations):
        # select parents
        parent_count = min(nr, len(X))
        parent_idx = np.argsort(F)[:parent_count]
        parents = X[parent_idx]
        parent_f = F[parent_idx]
        # generate offspring
        survivors = []
        survivor_f = []
        for pair_idx in range(int(len(parents) / 2)):
            first, second = rng.choice(len(parents), 2, replace=False)
            # select mother
            mother = min(first, second)
            alpha = rng.random((half, n))
            child1 = (
                alpha * parents[first]
                + (1.0 - alpha) * parents[second]
            )
            child2 = (
                alpha * parents[second]
                + (1.0 - alpha) * parents[first]
            )
            children = axiom_decode(np.vstack((child1, child2)))
            child_f = evaluate_komi(children, data)
            # remove father
            family = np.vstack((parents[[mother]], children))
            family_f = np.concatenate(([parent_f[mother]], child_f))
            # keep best siblings
            keep_count = max(int(len(family) * keep_rate), 1)
            best_idx = np.argsort(family_f)[:keep_count]
            survivors.append(family[best_idx])
            survivor_f.append(family_f[best_idx])
        offspring = np.vstack(survivors)
        offspring_f = np.concatenate(survivor_f)
        # generate mutants
        mutants = parents[
            rng.integers(0, len(parents), nm)
        ].copy()
        for j in range(len(mutants)):
            gene = rng.integers(0, n)
            # swap or reset gene
            if n > 1 and rng.random() < 0.5:
                other = (gene + rng.integers(1, n)) % n
                temp = mutants[j][gene]
                mutants[j][gene] = mutants[j][other]
                mutants[j][other] = temp
            else:
                mutants[j][gene] = rng.integers(1, 4)
        mutant_f = evaluate_komi(mutants, data)
        # preserve elite
        X = np.vstack((best_x[None, :], offspring, mutants))
        F = np.concatenate(([best_f], offspring_f, mutant_f))
        # refill population
        missing = population_size - len(X)
        if missing > 0:
            refill = kage_start_population(n, missing, rng)
            X = np.vstack((X, refill))
            F = np.concatenate((F, evaluate_komi(refill, data)))
        # select best population
        best_idx = np.argsort(F)[:population_size]
        X = X[best_idx]
        F = F[best_idx]
        # update best solution
        if F[0] < best_f:
            best_x = X[0].copy()
            best_f = F[0]
        history.append(float(best_f))
    # return results
    best_assignment = best_x.tolist()
    return {
        "bestAssignment": best_assignment,
        **evaluate(best_assignment, data),
        "history": history,
    }
