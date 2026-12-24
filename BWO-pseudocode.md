# Algorithm 1: Black Widow Optimization (minimization)

Matches `python/BWO/bwo.py`. Every score is the P08 penalized fitness F(x) = f(x) + λV(x) (P08.7) from `evaluator.py`, so constraint violations are always counted.

**Input:** F, n tasks, N, Gmax, PP, CR, PM, K children per pair (default ≈ n), tiers {1, 2, 3}

**Output:** best widow xbest, with f(xbest), V(xbest) and F(xbest)

```text
01  P ← RandomWidows(N, {1,2,3}^n); Evaluate F(P)
02  xbest ← Best(P); g ← 0
03  nr ← max(2, floor(PP·N)); nm ← floor(PM·N); h ← max(1, floor(K/2))
04  while g < Gmax do
05      R ← Best(P, nr)                            // sorted ascending by F
06      S ← ∅                                      // survivors
07      repeat floor(|R|/2) times:
08          (a, b) ← two different random widows of R
09          m ← Better(a, b)                       // mother; the father is eaten
10          for k = 1..h:                          // procreation
11              α ← Uniform[0,1]^n
12              u ← Decode(α·a + (1−α)·b)
13              v ← Decode(α·b + (1−α)·a)
14              H ← H ∪ {u, v}
15          Family ← {m} ∪ H; Evaluate F(H)
16          S ← S ∪ Best(Family, max(1, floor((1−CR)·|Family|)))   // sibling cannibalism
17          H ← ∅
18      M ← ∅
19      repeat nm times:                           // mutation
20          z ← copy of a random widow of R; i ← random gene
21          with prob. 0.5: swap z_i with another gene z_j
22          otherwise:      z_i ← random tier in {1,2,3}
23          M ← M ∪ {z}
24      Evaluate F(M)
25      C ← {xbest} ∪ S ∪ M                        // elitism
26      if |C| < N: C ← C ∪ RandomWidows(N − |C|); Evaluate F(new)
27      P ← Best(C, N); xbest ← Better(xbest, Best(P))
28      g ← g + 1
29  end while; return xbest, f(xbest), V(xbest), F(xbest)
```

`Decode(x)_i = min{3, max{1, floor(x_i + 0.5)}}`: the handbook's discrete decoding, so every child is a valid tier assignment.

## Algorithm at a glance

1. **PP / Procreation:** The best ⌊PP·N⌋ widows form the mating pool. Each random pair makes K children by blending the parents and decoding back to tiers.
2. **CR / Cannibalism:** The better parent (mother) survives and the father is dropped (sexual cannibalism). Only the best ⌊(1−CR)·|family|⌋ of mother plus children survive (sibling cannibalism).
3. **PM / Mutation:** ⌊PM·N⌋ copies of mating-pool widows get one gene changed: half the time two genes are swapped, otherwise one gene gets a random tier. Swapping alone keeps the number of cloud tasks the same; the reset can change it, which matters for the cloud quota (P08.3).
4. **Elitism and refill:** The best widow so far is always kept. If fewer than N candidates remain, random widows fill the gap. The best N become the next population.
5. **Stop:** after Gmax generations. `python/auto_run.py` can also stop a run at a fixed evaluation budget, the same for every algorithm.
