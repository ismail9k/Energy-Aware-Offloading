import data from "./data-100.json" with { type: "json" };
import * as GA from "./GA/ga.js";
import * as PSO from "./PSO/pso.js";

const resultGA = GA.runGA(data, {
    populationSize: 30,
    maxGenerations: 1000,
    tournamentSize: 10,
    mutationRate: 1 / data.workloads.length,
});

const resultPSO = PSO.runPSO(data, {
    swarmSize: 30,
    maxIterations: 1000,
    inertia: 0.5,
    cognitiveWeight: 1.5,
    socialWeight: 1.5,
    maxVelocity: 0.5,
});

const result = {
    GA: resultGA,
    PSO: resultPSO,
};

console.log(result);