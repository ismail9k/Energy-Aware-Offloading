export function randomTier() {
  return Math.floor(Math.random() * 3) + 1;
}

export function randomAssignment(numTasks) {
  return Array.from({ length: numTasks }, () => randomTier());
}

export function getTier(assignment, data, taskIndex) {
    return data.tiers[assignment[taskIndex]];
}

export function normalizeClipping(position) {
  return Math.max(1, Math.min(Math.floor(position + 0.5), 3));
}

export function sortByFitness(widows) {
  return [...widows].sort((a, b) => a.fitness - b.fitness);
}

export function shuffle(list) {
  const shuffled = [...list];
  for (let i = shuffled.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
  }
  return shuffled;
}
