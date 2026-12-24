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
export function getTier(assignment, data, taskIndex) {
    return data.tiers[assignment[taskIndex]];
}

// P08.1
export function taskEnergy(assignment, data, taskIndex) {
    const tier = getTier(assignment, data, taskIndex);
    return tier.energyPerUnit * data.workloads[taskIndex] + tier.communicationEnergy;
}

// P08.2-1
export function responseTime(assignment, data, taskIndex) {
    const tier = getTier(assignment, data, taskIndex);
    return data.workloads[taskIndex] / tier.speed + tier.communicationDelay;
}

// P08.2-2
export function meanTime(assignment, data) {
    const totalTime = data.workloads.reduce((total, _, i) => total + responseTime(assignment, data, i), 0);
    return totalTime / data.workloads.length;
}

// P08.3
export function cloudTaskCount(assignment) {
    return assignment.reduce((count, tier) => count + (tier === 3 ? 1 : 0), 0);
}

// P08.4:
export function totalEnergy(assignment, data) {
    return data.workloads.reduce((total, _, i) => total + taskEnergy(assignment, data, i), 0);
}

// P08.6
export function violation(assignment, data) {
    const timeExcess = Math.max(0, meanTime(assignment, data) / data.maxMeanTime - 1);
    const cloudExcess = Math.max(0, cloudTaskCount(assignment) / data.maxCloudTasks - 1);
    return timeExcess + cloudExcess;
}

// P08.7
// Fitness function
export function evaluate(assignment, data) {
    const f = totalEnergy(assignment, data);
    const V = violation(assignment, data);
    return { f, V, F: f + data.penalty * V };
}
