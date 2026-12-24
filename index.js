import data from "./data.json" with { type: "json" };
import * as GA from "./GA/ga.js";

const result = GA.runGA(data, {
    populationSize: 30,
    maxGenerations: 1000,
    tournamentSize: 10,
    mutationRate: 1 / data.workloads.length,
});

console.log(result);