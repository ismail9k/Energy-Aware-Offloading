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
    mutated[i] = randomTier(); // a swap alone can never bring in a missing tier
  }
  return mutated;
}


export function runBWO(data, { populationSize, maxGenerations, procreationRate, cannibalismRate, mutationRate }) {
  const createWidow = (assignment) => ({ assignment, fitness: evaluate(assignment, data).F });

  // ascending
  let population = sortByFitness(
    Array.from({ length: populationSize }, () => createWidow(randomAssignment(data.workloads.length)))
  );
  const history = [population[0].fitness];

  for (let generation = 0; generation < maxGenerations; generation++) {
    // elitism
    const candidates = population.slice(0, 2);

    // Shuffle(Top(P, ceil(PP·N)))
    const parents = shuffle(population.slice(0, Math.ceil(procreationRate * populationSize)));
    const children = [];
    for (let i = 0; i + 1 < parents.length; i += 2) {
      const [parent1, parent2] = [parents[i], parents[i + 1]];
      children.push(...procreate(parent1.assignment, parent2.assignment).map(createWidow));
      candidates.push(parent1.fitness <= parent2.fitness ? parent1 : parent2);
    }

    candidates.push(...cannibalize(children, cannibalismRate));

    // mutation: count first, because candidates grows inside the loop
    const numMutations = Math.round(mutationRate * candidates.length);
    for (let i = 0; i < numMutations; i++) {
      const widow = candidates[Math.floor(Math.random() * candidates.length)];
      candidates.push(createWidow(mutate(widow.assignment)));
    }

    // next generation
    candidates.push(...population.slice(0, 3));
    population = sortByFitness(candidates).slice(0, populationSize);
    history.push(population[0].fitness);
  }

  const bestAssignment = population[0].assignment;
  return { bestAssignment, ...evaluate(bestAssignment, data), history };
}
