import { evaluate } from "../evaluator.js";
import { randomAssignment, randomTier, normalizeClipping, sortByFitness, shuffle } from "../utils.js";

export function procreate(parent1, parent2) {
  const child1 = [];
  const child2 = [];
  for (let i = 0; i < parent1.length; i++) {
    const alpha = Math.random();
    child1.push(normalizeClipping(alpha * parent1[i] + (1 - alpha) * parent2[i]));
    child2.push(normalizeClipping(alpha * parent2[i] + (1 - alpha) * parent1[i]));
  }
  return [child1, child2];
}

export function cannibalize(children, cannibalismRate) {
  // Best(H, max(1,ceil((1−CR)·|H|))) 
  const numSurvivors = Math.max(1, Math.ceil((1 - cannibalismRate) * children.length));
  return [...children].sort((a, b) => a.fitness - b.fitness).slice(0, numSurvivors);
}

export function mutate(assignment) {
  const mutated = [...assignment];
  const i = Math.floor(Math.random() * mutated.length);
  if (Math.random() < 0.5) {
    const j = Math.floor(Math.random() * mutated.length);
    [mutated[i], mutated[j]] = [mutated[j], mutated[i]];
  } else {
    mutated[i] = randomTier();
  }
  return mutated;
}


export function runBWO(data, { populationSize, maxGenerations, procreationRate, cannibalismRate, mutationRate }) {
  const history = [population[0].fitness];
  const createWidow = (assignment) => ({ assignment, fitness: evaluate(assignment, data).F });

  // RandomWidows(N, bounds); Evaluate(P)
  let randomWidows = Array.from({ length: populationSize }, () => createWidow(randomAssignment(data.workloads.length)))

  for (let generation = 0; generation < maxGenerations; generation++) {
    // SortByObjective(P) 
    const population = sortByFitness(randomWidows);
    // elitism - Copy(Best(P, 2))
    const candidates = population.slice(0, 2);

    // Shuffle(Top(P, ceil(PP·N)))
    const parents = shuffle(population.slice(0, Math.ceil(procreationRate * populationSize)));
    const children = [];

    for (let i = 0; i + 1 < parents.length; i += 2) {
      // Procreate(a,b)
      const [parent1, parent2] = [parents[i], parents[i + 1]];
      children.push(...procreate(parent1.assignment, parent2.assignment).map(createWidow));
      candidates.push(parent1.fitness <= parent2.fitness ? parent1 : parent2);
    }

    // cannibalism
    candidates.push(...cannibalize(children, cannibalismRate));

    // mutation
    const numMutations = Math.round(mutationRate * candidates.length);
    for (let i = 0; i < numMutations; i++) {
      const widow = candidates[Math.floor(Math.random() * candidates.length)];
      candidates.push(createWidow(mutate(widow.assignment)));
    }

    // Best(P,3);
    candidates.push(...population.slice(0, 3));

    // RefillIfNeeded(C,N)
    while (candidates.length < populationSize) {
      candidates.push(createWidow(randomAssignment(data.workloads.length)));
    }

    population = sortByFitness(candidates).slice(0, populationSize);
    history.push(population[0].fitness);
  }

  const bestAssignment = population[0].assignment;
  return { bestAssignment, ...evaluate(bestAssignment, data), history };
}
