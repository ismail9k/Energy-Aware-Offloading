# Algorithm 1: Black Widow Optimization (minimization)

**Input:** f, N, Gmax, PP, CR, PM, bounds; τ = −∞ if unused

**Output:** best widow xbest and objective f(xbest)

```text
01  P ← RandomWidows(N, bounds); Evaluate(P)
02  xbest ← Best(P); g ← 0
03  while g < Gmax AND f(xbest) > τ do
04      P ← SortByObjective(P)                     // ascending
05      C ← Copy(Best(P, 2))                       // elitism
06      R ← Shuffle(Top(P, ceil(PP·N)))
07      H ← ∅                                      // children
08      for each disjoint parent pair (a,b) in R do
09          (u,v) ← Procreate(a,b, α ∈ [0,1]^D)
10          C ← C ∪ {Better(a,b)}                  // parent filter
11          H ← H ∪ {u,v}
12      end for
13      H ← Best(H, max(1,ceil((1−CR)·|H|)))       // cannibalism
14      C ← C ∪ H
15      repeat round(PM·|C|) times:
16          z ← RandomChoice(C); C ← C ∪ {Swap(z)}
17      C ← C ∪ Best(P,3); RefillIfNeeded(C,N)
18      P ← Best(C,N); xbest ← Better(xbest, Best(P))
19      g ← g + 1
20  end while; return xbest, f(xbest)
```

## Algorithm at a glance

1. **PP / Procreation:** Select an eligible mating pool and blend parent vectors.
2. **CR / Cannibalism:** Evaluate offspring and remove weaker ones.
3. **PM / Mutation:** Mutate selected survivors; retain competitive solutions.
4. **Stop:** Quality target (if used) OR maximum generations.
