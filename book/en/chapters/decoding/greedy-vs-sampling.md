# 3. Greedy vs Sampling {#3-greedy-vs-sampling}

## Greedy mode {#greedy}

```
temperature = 0.0
# or
top_k = 1
```

In the ordinary chain, either setting selects a leader among candidates surviving masks and transformations. If you change the filter order, check which stage selects the maximum.

!!! analogy "Everyday analogy"
    Think of a navigator who always takes the shortest-looking road at the current junction. A locally attractive turn can lead to a dead end three blocks later. [Greedy decoding](#greedy-sampling){.term-link} also chooses one step at a time. [Sampling](#sampling){.term-link} can take a less likely turn, leaving room for different routes.

### Advantages {#_6}

- A convenient baseline for comparing prompts.
- With fixed scores and a unique maximum, the choice is independent of the seed.

### Limitations {#_7}

- It can repeat an unhelpful phrase or select the wrong label.
- It optimizes the next step without searching globally for the best complete answer.
- With [GBNF](#4-grammar-gbnf), the grammar restricts the choice. The quality of values inside the format needs a separate check.

### Seed {#seed}

| Parameter | Type | Default |
| --- | --- | --- |
| `seed` | int | -1 (random) |

A fixed `seed` initializes the random selection process. For reproducibility, also record the model, template, software build, hardware, and batching settings. Pure argmax uses no random draw.

!!! analogy "Everyday analogy"
    A seed is like a deal number in a card game. With the same shuffling procedure and deal 42, everyone can play the same hand. A randomly chosen seed gives a fresh deal.

    **Important.** A fixed seed **does not guarantee** reproducibility across `llama.cpp` versions, backends (CUDA, Metal, or CPU), or batch sizes.

---
