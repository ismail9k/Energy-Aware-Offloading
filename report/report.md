# P08: Energy-Aware Task Offloading with GA, PSO and BWO

**Course:** Optimization Algorithms, MSc Software Engineering, Istinye University

## Abstract

This project assigns each of 300 tasks to a local device, an edge service or a cloud data center so that total energy is as low as possible, subject to a limit on mean response time and a limit on the number of cloud tasks. Three metaheuristics were implemented and compared: a Genetic Algorithm (GA), Particle Swarm Optimization (PSO) and Black Widow Optimization (BWO). Each was tuned over a parameter grid with 10 seeds per setting, for 630 runs in total. BWO gave the best result, with a mean energy of 3,030.55, which is 0.015% above the exact optimum of 3,030.1. GA reached 3,037.54 (0.25% above) and PSO 3,137.74 (3.55% above). The best BWO setting used 40% more function evaluations than the other two. When it is cut off at the same budget of 50,100 evaluations, it still ranks first, with a mean of 3,031.10.

## 1. Problem

### 1.1 Decision variable

A solution is an integer array **x** = (x₁, …, xₙ) with one gene per task. Gene xᵢ is the tier that runs task i: 1 = local, 2 = edge, 3 = cloud.

### 1.2 Model

| Quantity | Equation | Reference |
|---|---|---|
| Task energy | Eᵢ(x) = ε·wᵢ + κ, using the ε and κ of tier xᵢ | P08.1 |
| Response time | tᵢ = wᵢ / s + c, using the s and c of tier xᵢ; t̄ is the mean of tᵢ | P08.2 |
| Cloud tasks | N_c(x) = number of tasks with xᵢ = 3 | P08.3 |
| Objective | minimize f(x) = Σ Eᵢ(x) | P08.4 |
| Constraints | t̄(x) ≤ T_max and N_c(x) ≤ K_c | P08.5 |
| Violation | V(x) = max(0, t̄/T_max − 1) + max(0, N_c/K_c − 1) | P08.6 |
| Penalized score | F(x) = f(x) + λ·V(x) | P08.7 |

All three algorithms minimize F. A solution is feasible only when V = 0, and in that case F = f.

### 1.3 Test instance

| Tier | Energy per unit ε | Communication energy κ | Speed s | Delay c |
|---|---:|---:|---:|---:|
| 1 Local | 1.0 | 0 | 1 | 0 |
| 2 Edge | 0.5 | 3 | 4 | 1 |
| 3 Cloud | 0.2 | 6 | 10 | 3 |

| Parameter | Value |
|---|---:|
| Tasks n | 300 |
| Workloads wᵢ | random integers from 1 to 30, total 5,047 |
| Mean time limit T_max | 5.2380 |
| Cloud limit K_c | 60 (20% of tasks) |
| Penalty λ | 10,000 |

T_max is set 10% above the mean time of a reference assignment that sends the 60 largest tasks to the cloud and the rest to the edge. This guarantees that a feasible solution exists.

### 1.4 Reference values

This instance is small enough to solve exactly with dynamic programming over the cloud count and the total time. That gives a fixed point to measure the algorithms against.

| Assignment | f | V | Feasible |
|---|---:|---:|---|
| All local | 5,047.0 | 2.2118 | No |
| All edge | 3,423.5 | 0 | Yes |
| All cloud | 2,809.4 | 4.0000 | No |
| **Exact optimum** | **3,030.1** | **0** | **Yes** |

The optimal assignment found places 46 tasks locally, 194 at the edge and 60 in the cloud. It uses the whole cloud quota, but its mean time is 4.96 against a limit of 5.24. On this instance the cloud limit is therefore the constraint that matters, and the time limit has slack at the optimum.

## 2. Algorithms

**GA.** Tournament selection, single-point crossover and per-gene mutation that redraws the tier at random. The best chromosome is copied unchanged into the next generation.

**PSO.** Each particle has a real-valued position in [0.5, 3.5] per task. Positions are rounded to the nearest tier before scoring. Velocity combines inertia w, attraction to the particle's own best (c₁) and attraction to the swarm best (c₂), and is limited to ±1.

**BWO.** The best PP share of the population forms the mating pool. Each pair produces two children by blending the parents with random weights and rounding. The better parent of each pair is kept. Cannibalism removes the worst CR share of the children. Mutation then adds copies of candidates in which the tiers of two random tasks are swapped; PM sets how many. The best solutions are always carried forward, and random solutions fill the population if it falls short.

The algorithms were written first in JavaScript and then in Python. On the three-task example in `data.json`, all three algorithms in both versions return the same solution, [1, 2, 3], with f = 22 and V = 0. The experiments below use the Python version.

## 3. Experimental setup

| Setting | Value |
|---|---|
| Population or swarm size | 100 |
| Generations or iterations | 500 |
| Seeds | 0 to 9, the same for every setting |
| GA grid (9 settings) | mutation rate 0.5/n, 1/n, 2/n; tournament size 5, 10, 20 |
| PSO grid (27 settings) | w 0.1, 0.5, 0.9; c₁ 0.5, 1.5, 2.0; c₂ 0.5, 1.5, 2.0 |
| BWO grid (27 settings) | PP, CR and PM each 0.1, 0.5, 0.9 |
| Total runs | (9 + 27 + 27) × 10 = 630 |
| Machine | Apple M5 Pro, Python 3.9.18 |

The setting with the lowest mean F over 10 seeds is taken as the best for each algorithm.

**Evaluation budget.** GA and PSO score 100 solutions per generation, or 50,100 per run. In BWO the number depends on PP, CR and PM, and ranges from 37,600 to 102,600 per run. The best BWO setting scores 140 per generation, or 70,100 per run. To compare at equal budgets, Section 4.2 also reports that setting cut off at generation 357, which is 50,080 evaluations.

## 4. Results

### 4.1 Best setting of each algorithm

| | GA | PSO | BWO |
|---|---:|---:|---:|
| Parameters | mutation 2/n, tournament 10 | w 0.5, c₁ 2.0, c₂ 1.5 | PP 0.9, CR 0.9, PM 0.9 |
| Best f | 3,036.40 | 3,110.00 | **3,030.10** |
| Mean f | 3,037.54 | 3,137.74 | **3,030.55** |
| Standard deviation | 1.27 | 21.22 | **0.32** |
| Worst f | 3,040.30 | 3,187.20 | **3,031.30** |
| Mean V | 0 | 0 | 0 |
| Feasible runs | 10/10 | 10/10 | 10/10 |
| Mean gap to optimum | 0.25% | 3.55% | **0.015%** |
| Function evaluations | 50,100 | 50,100 | 70,100 |
| Mean runtime (s) | **6.35** | 12.94 | 10.25 |

All 30 runs are feasible, so F = f throughout this table. BWO found the exact optimum with seed 8.

![Final energy of the 10 runs of each algorithm's best setting](final_scores.png)

*Figure 1. Final energy per run. Vertical position within a row only separates overlapping points.*

### 4.2 Equal evaluation budget

| | Evaluations | Best F | Mean F | SD | Worst F | Mean gap |
|---|---:|---:|---:|---:|---:|---:|
| BWO, cut at generation 357 | 50,080 | 3,030.40 | 3,031.10 | 0.39 | 3,031.70 | 0.033% |
| GA | 50,100 | 3,036.40 | 3,037.54 | 1.27 | 3,040.30 | 0.25% |
| PSO | 50,100 | 3,110.00 | 3,137.74 | 21.22 | 3,187.20 | 3.55% |

The ranking does not change. At this budget, the worst BWO run is better than the best GA run, and the worst GA run is better than the best PSO run. A two-sided exact Mann-Whitney test gives p ≈ 1.1 × 10⁻⁵ for each pair, the smallest value possible with 10 runs per group.

### 4.3 Convergence

![Gap to the exact optimum against function evaluations](convergence.png)

*Figure 2. Mean gap to the optimum over 10 seeds, on a log scale. Bands show the best and worst run. The BWO band leaves the bottom of the chart where one run reaches the optimum.*

| Mean F after | GA | PSO | BWO |
|---|---:|---:|---:|
| Start | 14,238.4 | 14,361.6 | 14,238.4 |
| 50 generations | 4,015.0 | 3,252.8 | 3,151.9 |
| 100 generations | 3,142.6 | 3,200.1 | 3,091.8 |
| 200 generations | 3,069.5 | 3,164.1 | 3,046.9 |
| 500 generations | 3,037.5 | 3,137.7 | 3,030.6 |

PSO improves quickly at first and then flattens at about 3.5% above the optimum. GA starts slowest but passes PSO within 100 generations. GA and BWO are close at around 20,000 evaluations, after which BWO pulls ahead.

### 4.4 Effect of the parameters

Each cell is the mean F over all runs that use that value, with feasible runs in brackets.

| Algorithm | Parameter | Low | Middle | High |
|---|---|---:|---:|---:|
| GA | Mutation 0.5/n, 1/n, 2/n | 3,083.4 (30/30) | 3,052.6 (30/30) | **3,039.2** (30/30) |
| GA | Tournament 5, 10, 20 | **3,055.1** (30/30) | 3,059.9 (30/30) | 3,060.2 (30/30) |
| PSO | w 0.1, 0.5, 0.9 | **3,320.7** (70/90) | 3,394.6 (48/90) | 4,879.3 (1/90) |
| PSO | c₁ 0.5, 1.5, 2.0 | 3,906.3 (17/90) | **3,762.2** (48/90) | 3,926.2 (54/90) |
| PSO | c₂ 0.5, 1.5, 2.0 | **3,668.6** (40/90) | 3,995.7 (38/90) | 3,930.4 (41/90) |
| BWO | PP 0.1, 0.5, 0.9 | 3,157.0 (76/90) | 3,051.5 (90/90) | **3,041.8** (90/90) |
| BWO | CR 0.1, 0.5, 0.9 | **3,057.0** (90/90) | 3,073.0 (85/90) | 3,120.2 (81/90) |
| BWO | PM 0.1, 0.5, 0.9 | 3,157.2 (76/90) | 3,050.7 (90/90) | **3,042.3** (90/90) |

- **GA** was feasible in all 90 runs. Mutation rate mattered much more than tournament size.
- **PSO** was feasible in 119 of 270 runs and was the most sensitive to its parameters. With w = 0.9, only 1 of 90 runs was feasible.
- **BWO** was feasible in 256 of 270 runs. All 14 infeasible runs had both PP and PM at 0.1.
- **CR interacts with the other two.** On average, a high CR is worse, but the best setting has CR = 0.9 together with high PP and PM. Strong selection helps only when enough new solutions are being produced. Averages over one parameter hide this.

## 5. Discussion

The explanations here are interpretations that fit the results. They were not tested separately.

**BWO.** Its swap mutation exchanges the tiers of two tasks, so the number of tasks in each tier stays the same. Once the cloud quota is full, a swap can improve which tasks use the cloud without breaking the quota. GA mutation changes one task at a time, so adding a cloud task to a full quota is penalized. With λ = 10,000 and K_c = 60, one extra cloud task costs about 167 in penalty, far more than it can save.

**PSO.** The tiers are categories, but PSO treats them as points on a line. Moving from local to cloud means passing through edge, and many small position changes round back to the same tier. This may explain why it stalls early.

**Cost.** GA was the fastest, at 6.35 s per run, and its mean is within 0.25% of the optimum. It is a reasonable choice when runtime matters more than the last fraction of a percent.

## 6. Limitations

- **One instance.** All results come from a single 300-task instance. The ranking may differ for other sizes, workloads or tighter time limits.
- **Workload seed not recorded.** The generator did not fix a random seed, so the instance can be reproduced only from the saved file `data-experiment.json`, which is submitted with the code.
- **Unequal budgets in the grid.** The runs matched generations, not function evaluations. Section 4.2 corrects this for the best BWO setting only.
- **Same seeds for tuning and reporting.** The best settings were chosen and reported on the same 10 runs, so their means may be slightly optimistic.
- **Unequal tuning effort.** GA had 9 settings, and PSO and BWO had 27 each. PSO's velocity limit was fixed at 1 and not tuned.
- **Best values at the edge of the grid.** The best GA mutation rate and all three best BWO values are the highest ones tested, so better settings may lie beyond them.

## 7. Conclusion

BWO was the best of the three algorithms on this instance. Its mean energy was 3,030.55, or 0.015% above the exact optimum, and it kept its lead at an equal evaluation budget. GA was second at 0.25%, was the fastest, and was feasible under every setting tested. PSO was third at 3.55% and depended heavily on its parameters. Useful next steps are to repeat the comparison on several instances with recorded seeds, and to match evaluation budgets from the start.

## 8. Use of AI tools

[Complete this in your own words, covering the code as well.] Claude (Anthropic) was used to draft this report, compute the summary statistics and the exact optimum, and draw the figures from the experiment output.

## References

1. *20 Optimization Project Formulations*, Istinye University, P08: Energy-Aware Task Offloading, pp. 18-19.
2. J. H. Holland, *Adaptation in Natural and Artificial Systems*. University of Michigan Press, 1975.
3. J. Kennedy and R. Eberhart, "Particle swarm optimization," *Proc. IEEE International Conference on Neural Networks*, 1995, pp. 1942-1948.
4. V. Hayyolalam and A. A. Pourhaji Kazem, "Black Widow Optimization Algorithm: A novel meta-heuristic approach for solving engineering optimization problems," *Engineering Applications of Artificial Intelligence*, vol. 87, 103249, 2020.

## Appendix: all 63 settings

Ten runs per setting, sorted by mean F. The same figures are in `campaign_B/campaign_B_summary.csv`.

### GA

| Mutation rate | Tournament | Evaluations | Feasible | Best F | Mean F | SD F | Worst F | Mean f | Mean V | Time (s) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.00667 | 10 | 50,100 | 10/10 | 3,036.40 | 3,037.54 | 1.27 | 3,040.30 | 3,037.54 | 0.0000 | 6.35 |
| 0.00667 | 5 | 50,100 | 10/10 | 3,035.70 | 3,038.88 | 1.72 | 3,041.20 | 3,038.88 | 0.0000 | 6.31 |
| 0.00667 | 20 | 50,100 | 10/10 | 3,037.60 | 3,041.32 | 3.42 | 3,047.50 | 3,041.32 | 0.0000 | 6.47 |
| 0.00333 | 5 | 50,100 | 10/10 | 3,040.00 | 3,047.64 | 5.46 | 3,058.00 | 3,047.64 | 0.0000 | 6.28 |
| 0.00333 | 10 | 50,100 | 10/10 | 3,046.60 | 3,054.27 | 4.10 | 3,060.70 | 3,054.27 | 0.0000 | 6.36 |
| 0.00333 | 20 | 50,100 | 10/10 | 3,048.40 | 3,055.84 | 5.85 | 3,066.10 | 3,055.84 | 0.0000 | 6.46 |
| 0.00167 | 5 | 50,100 | 10/10 | 3,068.50 | 3,078.74 | 7.24 | 3,091.30 | 3,078.74 | 0.0000 | 6.21 |
| 0.00167 | 20 | 50,100 | 10/10 | 3,067.00 | 3,083.52 | 9.19 | 3,097.00 | 3,083.52 | 0.0000 | 6.52 |
| 0.00167 | 10 | 50,100 | 10/10 | 3,080.20 | 3,088.00 | 6.80 | 3,102.40 | 3,088.00 | 0.0000 | 6.32 |

### PSO

| w | c1 | c2 | Evaluations | Feasible | Best F | Mean F | SD F | Worst F | Mean f | Mean V | Time (s) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.5 | 2.0 | 1.5 | 50,100 | 10/10 | 3,110.00 | 3,137.74 | 21.22 | 3,187.20 | 3,137.74 | 0.0000 | 12.94 |
| 0.1 | 1.5 | 2.0 | 50,100 | 10/10 | 3,124.60 | 3,154.51 | 24.88 | 3,186.50 | 3,154.51 | 0.0000 | 13.13 |
| 0.5 | 1.5 | 2.0 | 50,100 | 10/10 | 3,146.70 | 3,161.04 | 13.39 | 3,190.20 | 3,161.04 | 0.0000 | 12.96 |
| 0.1 | 2.0 | 1.5 | 50,100 | 10/10 | 3,160.80 | 3,204.53 | 38.48 | 3,268.20 | 3,204.53 | 0.0000 | 13.03 |
| 0.5 | 2.0 | 2.0 | 50,100 | 9/10 | 3,174.60 | 3,209.86 | 29.36 | 3,262.13 | 3,209.23 | 0.0001 | 13.01 |
| 0.1 | 2.0 | 2.0 | 50,100 | 10/10 | 3,184.20 | 3,215.39 | 15.38 | 3,236.30 | 3,215.39 | 0.0000 | 13.12 |
| 0.5 | 1.5 | 1.5 | 50,100 | 8/10 | 3,179.90 | 3,291.23 | 163.21 | 3,654.16 | 3,225.21 | 0.0066 | 12.94 |
| 0.1 | 1.5 | 1.5 | 50,100 | 6/10 | 3,215.10 | 3,304.39 | 71.38 | 3,385.91 | 3,264.98 | 0.0039 | 13.18 |
| 0.5 | 2.0 | 0.5 | 50,100 | 5/10 | 3,248.30 | 3,366.61 | 106.99 | 3,596.50 | 3,308.59 | 0.0058 | 12.94 |
| 0.1 | 2.0 | 0.5 | 50,100 | 10/10 | 3,332.40 | 3,367.71 | 18.49 | 3,391.40 | 3,367.71 | 0.0000 | 13.02 |
| 0.1 | 1.5 | 0.5 | 50,100 | 10/10 | 3,344.00 | 3,373.93 | 18.11 | 3,397.40 | 3,373.93 | 0.0000 | 13.08 |
| 0.1 | 0.5 | 0.5 | 50,100 | 9/10 | 3,348.90 | 3,387.33 | 32.55 | 3,460.04 | 3,379.86 | 0.0007 | 13.02 |
| 0.1 | 0.5 | 1.5 | 50,100 | 4/10 | 3,223.00 | 3,400.79 | 181.03 | 3,825.74 | 3,282.41 | 0.0118 | 13.06 |
| 0.5 | 1.5 | 0.5 | 50,100 | 4/10 | 3,284.90 | 3,427.67 | 169.84 | 3,845.14 | 3,324.06 | 0.0104 | 13.03 |
| 0.1 | 0.5 | 2.0 | 50,100 | 1/10 | 3,247.20 | 3,478.06 | 203.67 | 3,957.09 | 3,276.42 | 0.0202 | 13.02 |
| 0.5 | 0.5 | 2.0 | 50,100 | 1/10 | 3,207.10 | 3,538.50 | 262.88 | 3,893.98 | 3,274.05 | 0.0264 | 13.01 |
| 0.9 | 1.5 | 0.5 | 50,100 | 0/10 | 3,266.11 | 3,583.17 | 349.13 | 4,466.55 | 3,280.45 | 0.0303 | 12.98 |
| 0.5 | 0.5 | 0.5 | 50,100 | 1/10 | 3,319.80 | 3,707.69 | 243.20 | 4,145.23 | 3,344.16 | 0.0364 | 13.16 |
| 0.5 | 0.5 | 1.5 | 50,100 | 0/10 | 3,243.90 | 3,711.29 | 307.15 | 4,228.76 | 3,295.87 | 0.0415 | 13.07 |
| 0.9 | 0.5 | 0.5 | 50,100 | 1/10 | 3,244.10 | 3,742.74 | 262.27 | 4,023.20 | 3,287.89 | 0.0455 | 12.97 |
| 0.9 | 0.5 | 1.5 | 50,100 | 0/10 | 4,475.93 | 4,982.02 | 353.74 | 5,663.80 | 3,400.31 | 0.1582 | 13.06 |
| 0.9 | 2.0 | 0.5 | 50,100 | 0/10 | 4,405.87 | 5,060.52 | 359.59 | 5,594.73 | 3,397.52 | 0.1663 | 13.17 |
| 0.9 | 2.0 | 2.0 | 50,100 | 0/10 | 4,940.46 | 5,199.94 | 167.33 | 5,538.40 | 3,437.89 | 0.1762 | 13.23 |
| 0.9 | 0.5 | 2.0 | 50,100 | 0/10 | 4,940.46 | 5,208.00 | 169.80 | 5,538.40 | 3,439.74 | 0.1768 | 13.10 |
| 0.9 | 1.5 | 2.0 | 50,100 | 0/10 | 4,940.46 | 5,208.00 | 169.80 | 5,538.40 | 3,439.74 | 0.1768 | 13.38 |
| 0.9 | 1.5 | 1.5 | 50,100 | 0/10 | 5,063.01 | 5,355.80 | 270.54 | 5,813.29 | 3,437.04 | 0.1919 | 13.08 |
| 0.9 | 2.0 | 1.5 | 50,100 | 0/10 | 5,167.10 | 5,573.92 | 343.17 | 6,052.72 | 3,469.54 | 0.2104 | 13.20 |

### BWO

| PP | CR | PM | Evaluations | Feasible | Best F | Mean F | SD F | Worst F | Mean f | Mean V | Time (s) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.9 | 0.9 | 0.9 | 70,100 | 10/10 | 3,030.10 | 3,030.55 | 0.32 | 3,031.30 | 3,030.55 | 0.0000 | 10.25 |
| 0.9 | 0.9 | 0.5 | 65,600 | 10/10 | 3,030.40 | 3,031.45 | 0.81 | 3,032.70 | 3,031.45 | 0.0000 | 10.35 |
| 0.5 | 0.9 | 0.9 | 57,600 | 10/10 | 3,030.40 | 3,032.14 | 1.55 | 3,035.20 | 3,032.14 | 0.0000 | 9.31 |
| 0.9 | 0.1 | 0.9 | 102,600 | 10/10 | 3,030.60 | 3,033.75 | 2.00 | 3,037.40 | 3,033.75 | 0.0000 | 13.73 |
| 0.9 | 0.5 | 0.9 | 86,600 | 10/10 | 3,031.10 | 3,033.85 | 2.19 | 3,037.20 | 3,033.85 | 0.0000 | 11.98 |
| 0.9 | 0.5 | 0.5 | 68,100 | 10/10 | 3,031.70 | 3,035.53 | 2.09 | 3,038.90 | 3,035.53 | 0.0000 | 10.03 |
| 0.9 | 0.1 | 0.5 | 77,100 | 10/10 | 3,033.90 | 3,036.35 | 2.29 | 3,040.60 | 3,036.35 | 0.0000 | 10.99 |
| 0.5 | 0.1 | 0.9 | 57,600 | 10/10 | 3,033.70 | 3,036.58 | 2.75 | 3,042.10 | 3,036.58 | 0.0000 | 7.75 |
| 0.5 | 0.9 | 0.5 | 57,600 | 10/10 | 3,033.70 | 3,037.07 | 4.45 | 3,049.00 | 3,037.07 | 0.0000 | 9.84 |
| 0.5 | 0.5 | 0.9 | 48,600 | 10/10 | 3,033.60 | 3,037.61 | 2.66 | 3,041.90 | 3,037.61 | 0.0000 | 6.79 |
| 0.5 | 0.1 | 0.5 | 43,100 | 10/10 | 3,033.90 | 3,039.42 | 3.92 | 3,045.70 | 3,039.42 | 0.0000 | 6.16 |
| 0.5 | 0.5 | 0.5 | 47,600 | 10/10 | 3,034.90 | 3,040.21 | 3.75 | 3,047.80 | 3,040.21 | 0.0000 | 7.40 |
| 0.9 | 0.5 | 0.1 | 49,600 | 10/10 | 3,044.60 | 3,051.45 | 3.95 | 3,058.20 | 3,051.45 | 0.0000 | 8.05 |
| 0.9 | 0.1 | 0.1 | 51,600 | 10/10 | 3,041.80 | 3,051.79 | 7.43 | 3,064.60 | 3,051.79 | 0.0000 | 8.29 |
| 0.1 | 0.1 | 0.9 | 45,600 | 10/10 | 3,042.40 | 3,052.14 | 4.87 | 3,058.60 | 3,052.14 | 0.0000 | 8.15 |
| 0.1 | 0.5 | 0.9 | 47,600 | 10/10 | 3,050.20 | 3,058.05 | 3.89 | 3,062.70 | 3,058.05 | 0.0000 | 8.64 |
| 0.1 | 0.9 | 0.9 | 49,600 | 10/10 | 3,051.70 | 3,066.43 | 7.24 | 3,077.70 | 3,066.43 | 0.0000 | 9.19 |
| 0.1 | 0.1 | 0.5 | 45,600 | 10/10 | 3,056.80 | 3,066.47 | 5.18 | 3,076.40 | 3,066.47 | 0.0000 | 8.41 |
| 0.5 | 0.1 | 0.1 | 37,600 | 10/10 | 3,054.20 | 3,066.62 | 7.16 | 3,080.20 | 3,066.62 | 0.0000 | 6.34 |
| 0.5 | 0.5 | 0.1 | 47,600 | 10/10 | 3,057.60 | 3,070.16 | 8.11 | 3,086.10 | 3,070.16 | 0.0000 | 8.36 |
| 0.9 | 0.9 | 0.1 | 65,600 | 10/10 | 3,063.90 | 3,071.39 | 5.48 | 3,078.20 | 3,071.39 | 0.0000 | 11.24 |
| 0.1 | 0.5 | 0.5 | 47,600 | 10/10 | 3,068.70 | 3,076.78 | 5.30 | 3,085.40 | 3,076.78 | 0.0000 | 8.88 |
| 0.1 | 0.9 | 0.5 | 49,600 | 10/10 | 3,078.00 | 3,093.06 | 7.80 | 3,101.80 | 3,093.06 | 0.0000 | 9.38 |
| 0.5 | 0.9 | 0.1 | 57,600 | 10/10 | 3,086.50 | 3,103.37 | 11.41 | 3,118.60 | 3,103.37 | 0.0000 | 10.37 |
| 0.1 | 0.1 | 0.1 | 45,600 | 10/10 | 3,120.20 | 3,129.94 | 8.98 | 3,143.60 | 3,129.94 | 0.0000 | 8.70 |
| 0.1 | 0.5 | 0.1 | 47,600 | 5/10 | 3,162.70 | 3,253.62 | 99.36 | 3,458.26 | 3,196.97 | 0.0057 | 9.09 |
| 0.1 | 0.9 | 0.1 | 49,600 | 1/10 | 3,196.90 | 3,616.17 | 227.87 | 3,984.05 | 3,216.14 | 0.0400 | 9.46 |
