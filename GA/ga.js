import { evaluate } from "../evaluator.js";

// generate one chromosome
export function randomChromosome(numTasks) {
    const chromosome = [];
    for (let i = 0; i < numTasks; i++) {
        chromosome.push(Math.floor(Math.random() * 3) + 1);
    }
    return chromosome;
}


// generate population of chromosomes
export function createPopulation(populationSize, numTasks) {
    const population = [];
    for (let i = 0; i < populationSize; i++) {
        population.push(randomChromosome(numTasks));
    }
    return population;
}


// select one chromosome form poulation
export function tournamentSelection(population, scores, tournamentSize) {
    const selected = [];
    for (let i = 0; i < tournamentSize; i++) {
        const randomIndex = Math.floor(Math.random() * population.length);
        selected.push({ chromosome: population[randomIndex], score: scores[randomIndex] });
    }
    selected.sort((a, b) => a.score - b.score);
    return selected[0].chromosome;
}


// we will use single point crossover,
// mabe later we could introudce two points crossover 
export function crossover(parentA, parentB, points = 1) {
  const crossoverPoint = 1 + Math.floor(Math.random() * (parentA.length - 1));
  const childA = [...parentA.slice(0, crossoverPoint), ...parentB.slice(crossoverPoint)];
  const childB = [...parentB.slice(0, crossoverPoint), ...parentA.slice(crossoverPoint)];
  return [childA, childB];
}


export function mutate(chromosome, mutationRate) {
    return chromosome.map((tier) => {
        const shouldMutate = Math.random() < mutationRate;
        if (!shouldMutate) return tier;
        return Math.floor(Math.random() * 3) + 1; // random tier: 1, 2 or 3
    });
}

export function runGA(data, { populationSize, maxGenerations, tournamentSize, mutationRate }) {
    let population = createPopulation(populationSize, data.workloads.length);
    const history = []; // best F of each generation

    for (let generation = 0; generation < maxGenerations; generation++) {
        const scores = population.map((chromosome) => evaluate(chromosome, data).F);
        const bestIndex = scores.indexOf(Math.min(...scores));
        history.push(scores[bestIndex]);

        const newPopulation = [population[bestIndex]]; // elitism: the best one always survives

        while (newPopulation.length < populationSize) {
            // selection
            const parentA = tournamentSelection(population, scores, tournamentSize);
            const parentB = tournamentSelection(population, scores, tournamentSize);
            // crossover
            const [childA, childB] = crossover(parentA, parentB);
            // mutation
            newPopulation.push(mutate(childA, mutationRate));
            if (newPopulation.length < populationSize) {
                newPopulation.push(mutate(childB, mutationRate));
            }
        }

        population = newPopulation;
    }

    // Evaluate final population and return the best chromosome
    const finalScores = population.map((chromosome) => evaluate(chromosome, data).F);
    const bestIndex = finalScores.indexOf(Math.min(...finalScores));
    history.push(finalScores[bestIndex]);

    const bestAssignment = population[bestIndex];
    return { bestAssignment, ...evaluate(bestAssignment, data), history };
}