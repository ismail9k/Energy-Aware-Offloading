import { writeFileSync } from "node:fs";
import smallData from "./data.json" with { type: "json" };
import { meanTime } from "./evaluator.js";

export function generateData(numTasks, tiers) {
    const workloads = Array.from({ length: numTasks }, () => Math.floor(Math.random() * 30) + 1); // 1 to 30
    const maxCloudTasks = Math.max(1, Math.round(numTasks * 0.2));

    // Reference assignment: the largest tasks go to the cloud, the rest to the edge.
    // It meets both limits, so a feasible solution always exists.
    const largestFirst = workloads.map((_, i) => i).sort((a, b) => workloads[b] - workloads[a]);
    const reference = Array(numTasks).fill(2);
    largestFirst.slice(0, maxCloudTasks).forEach((i) => (reference[i] = 3));
    const maxMeanTime = meanTime(reference, { workloads, tiers }) * 1.02;

    return { workloads, tiers, maxMeanTime, maxCloudTasks, penalty: 100000 };
}

for (const numTasks of [100, 1000]) {
    const data = generateData(numTasks, smallData.tiers);
    writeFileSync(new URL(`./data-${numTasks}.json`, import.meta.url), JSON.stringify(data, null, 2));
}
