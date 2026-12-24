import data from "../data.json" with { type: "json" };
import * as GA from "./GA/ga.js";
import * as PSO from "./PSO/pso.js";
import * as BWO from "./BWO/bwo.js";

const SIZE = 300;
const ITERATIONS = 100;

const resultGA = GA.runGA(data, {
    populationSize: SIZE,
    maxGenerations: ITERATIONS,
    tournamentSize: 10,
    mutationRate: 1 / data.workloads.length,
});

const resultPSO = PSO.runPSO(data, {
    swarmSize: SIZE,
    maxIterations: ITERATIONS,
    inertia: 0.5,
    cognitiveWeight: 1.5,
    socialWeight: 1.5,
    maxVelocity: 0.5,
});

const resultBWO = BWO.runBWO(data, {
    populationSize: SIZE,
    maxGenerations: ITERATIONS,
    procreationRate: 0.5,
    cannibalismRate: 0.5,
    mutationRate: 1 / data.workloads.length,
});

const result = {
    GA: resultGA,
    PSO: resultPSO,
    BWO: resultBWO,
};

console.log(result);