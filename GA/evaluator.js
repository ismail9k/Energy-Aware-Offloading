/** 
 * Tiers:
 * 1. Local
 * 2. Edge
 * 3. Cloud
 *
 * symbols in data.json:
 * w = workloads, epsilon = energyPerUnit, kappa = communicationEnergy,
 * s = speed, c = communicationDelay,
 * T_max = maxMeanTime, K_c = maxCloudTasks, lambda = penalty
*/


// utils
export function getTier(chromosome, data, taskIndex) {
    return data.tiers[chromosome[taskIndex]];
}

// P08.1
export function taskEnergy(chromosome, data, taskIndex) {
    const tier = getTier(chromosome, data, taskIndex);
    return tier.energyPerUnit * data.workloads[taskIndex] + tier.communicationEnergy;
}

// P08.2-1
export function responseTime(chromosome, data, taskIndex) {
    const tier = getTier(chromosome, data, taskIndex);
    return data.workloads[taskIndex] / tier.speed + tier.communicationDelay;
}

// P08.2-2
export function meanTime(chromosome, data) {
    const totalTime = data.workloads.reduce((total, _, i) => total + responseTime(chromosome, data, i), 0);
    return totalTime / data.workloads.length;
}

// P08.3
export function cloudTaskCount(chromosome) {
    return chromosome.reduce((count, tier) => count + (tier === 3 ? 1 : 0), 0);
}

// P08.4:
export function totalEnergy(chromosome, data) {
    return data.workloads.reduce((total, _, i) => total + taskEnergy(chromosome, data, i), 0);
}

// P08.6
export function violation(chromosome, data) {
    const timeExcess = Math.max(0, meanTime(chromosome, data) / data.maxMeanTime - 1);
    const cloudExcess = Math.max(0, cloudTaskCount(chromosome) / data.maxCloudTasks - 1);
    return timeExcess + cloudExcess;
}

// P08.7
// Fitness function
export function evaluate(chromosome, data) {
    const f = totalEnergy(chromosome, data);
    const V = violation(chromosome, data);
    return { f, V, F: f + data.penalty * V };
}
