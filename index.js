import data from "./data.json" with { type: "json" };
import { runGA } from "./GA/ga.js";

const result = runGA(data, {
    populationSize: 30,
    maxGenerations: 1000,
    tournamentSize: 10,
    mutationRate: 1 / data.workloads.length,
});

console.log(result);