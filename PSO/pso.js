import { evaluate } from "../evaluator.js";

export function normalizeClipping(position) {
  return Math.max(1, Math.min(Math.floor(position + 0.5), 3));
}

export function updateVelocity(velocity, position, pBest, gBest, options) {
  const { inertia, cognitiveWeight, socialWeight, maxVelocity, random1, random2 } = options;
  
  const newVelocity = velocity.map((v, i) => {
    const inertiaComponent = inertia * v;
    const cognitiveComponent = cognitiveWeight * random1[i] * (pBest[i] - position[i]);
    const socialComponent = socialWeight * random2[i] * (gBest[i] - position[i]);
    const total = inertiaComponent + cognitiveComponent + socialComponent;
    return Math.max(-maxVelocity, Math.min(total, maxVelocity));
  });
  
  return newVelocity;
}

// positions stay decimal; round with normalizeClipping only before evaluate
export function updatePosition(position, velocity) {
  const newPosition = position.map((p, i) => Math.max(0.5, Math.min(p + velocity[i], 3.5)));
  return newPosition;
}

// one value per task
function randomList(numTasks) {
  return Array.from({ length: numTasks }, () => Math.random());
}

export function runPSO(data, { swarmSize, maxIterations, inertia, cognitiveWeight, socialWeight, maxVelocity }) {
  const numTasks = data.workloads.length;
  const score = (position) => evaluate(position.map(normalizeClipping), data).F;

  const swarm = Array.from({ length: swarmSize }, () => {
    const position = randomList(numTasks).map((r) => 0.5 + r * 3);
    return { position, velocity: Array(numTasks).fill(0), pBest: position, pBestScore: score(position) };
  });

  let { pBest: gBest, pBestScore: gBestScore } = swarm.reduce((a, b) => (b.pBestScore < a.pBestScore ? b : a));
  const history = [gBestScore];

  for (let iteration = 0; iteration < maxIterations; iteration++) {
    for (const particle of swarm) {
      particle.velocity = updateVelocity(particle.velocity, particle.position, particle.pBest, gBest, {
        inertia,
        cognitiveWeight,
        socialWeight,
        maxVelocity,
        random1: randomList(numTasks),
        random2: randomList(numTasks),
      });
      particle.position = updatePosition(particle.position, particle.velocity);

      const newScore = score(particle.position);
      if (newScore < particle.pBestScore) {
        particle.pBest = particle.position;
        particle.pBestScore = newScore;
      }
      if (newScore < gBestScore) {
        gBest = particle.position;
        gBestScore = newScore;
      }
    }
    history.push(gBestScore);
  }

  const bestAssignment = gBest.map(normalizeClipping);
  return { bestAssignment, ...evaluate(bestAssignment, data), history };
}
