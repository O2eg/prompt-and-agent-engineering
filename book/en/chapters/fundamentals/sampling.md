# From probabilities to practice: choosing a token {#sampling}

> Here we connect [logits and probabilities](#logits-softmax) with the choice of the next token. [Part 2](#llamacpp) examines the filters individually.

Once [logits](#logits){.term-link} have been converted to probabilities with [softmax](#softmax){.term-link}, the system still has to **choose one token**. Sampling is a way to make that choice.

## Greedy decoding and random sampling {#greedy-sampling}

**Greedy decoding** takes a highest-probability token at every step. With a unique maximum and fixed scores the choice is deterministic, but the result can be dull, repetitive, or stuck in a loop.

**Stochastic [sampling](#sampling){.term-link}** draws a token from the final probability distribution.

!!! analogy "Everyday analogy"
    Two dishes remain on the menu. If their final probabilities are 0.8 and 0.2, a random draw occasionally serves the second. With those same scores, greedy always serves the first.

## Sampling parameters as a series of filters {#sampling_1}

Stages in a sampler chain can change candidate scores or exclude candidates.

- **[Temperature](#21-temperature){.term-link}** changes how sharply the leaders stand out.
- **[Top-K](#22-top-k){.term-link}** retains at most the K highest-ranked tokens.
- **[Top-P](#23-top-p-nucleus-sampling){.term-link}** keeps the beginning of the probability-ranked list until it covers mass p, such as 0.95.
- **[Min-P](#24-min-p){.term-link}** excludes tokens whose probability is too small relative to the leader.
- **[Repeat penalty](#51-repeat-penalty){.term-link}** penalizes tokens that have already appeared.

!!! analogy "Everyday analogy"
    Imagine water passing through successive filters. The first removes coarse particles, the next acts on what got through, and only the remaining water reaches the tap. Likewise, the next selection stage sees only the surviving candidates. Order and settings both matter.

**Further reading.** See [Part 2: Decoding parameters](#1) for individual settings, interactions, conflicts, and starting configurations. [Part 3: Prompt structure](#llm) explores how changing a prompt changes the distribution used in [sampling](#sampling){.term-link}.
