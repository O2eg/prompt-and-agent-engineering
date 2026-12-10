# From model output to generation: logits and softmax {#logits-softmax}

> This chapter connects model architecture to the [choice of the next token](#1).

## Logits {#logits}

After processing the context through its [attention](#8-attention-self-attention){.term-link} layers and transforming the embeddings, the model produces **logits**: one unnormalized score for **every** token in the vocabulary.

With a vocabulary of 32,000 tokens, each generation step produces 32,000 numbers. A score can be positive or negative, large or small. A higher logit means the model favors that token more strongly.

!!! analogy "Everyday analogy"
    Imagine judges’ scores penciled in at a competition: 9.5 for one contestant, 3.2 for another, and −1.7 for a third. They are raw scores. To interpret them as chances of winning, you need a further calculation.

**Where this leads.** Logits feed into [softmax](#softmax){.term-link}, which turns them into probabilities, and into the [sampling](#sampling){.term-link} pipeline in [Part 2](#1). [Temperature](#21-temperature){.term-link}, [logit bias](#71-logit-bias){.term-link}, and [repeat penalty](#51-repeat-penalty){.term-link} can **modify logits directly** before the distribution is used for selection.

## Softmax {#softmax}

Softmax turns finite [logits](#logits){.term-link} into **probabilities** that are positive and sum to 1.

```
P(token_i) = exp(logit_i) / Σ exp(logit_j)
```

A token with logit 10 receives a much higher probability than one with logit 2. Exponentiation turns a difference in logits into a **ratio** of probabilities.

!!! analogy "Everyday analogy"
    Imagine a contest with scores of 10, 5, and 1. Softmax doesn’t split the chances in the ratio 10:5:1. After exponentiation and normalization, the contestants receive roughly 99.3%, 0.7%, and 0.01%. The leader gets nearly all the probability.

For T > 0, temperature scaling divides the scores by T. With a fixed set of candidates, T < 1 strengthens the leaders’ advantage and T > 1 flattens the distribution. As T approaches zero, mass concentrates on the maxima. In ordinary llama.cpp decoding, T = 0 switches to greedy selection.

In the default llama.cpp chain, temperature comes after top-P. Moving it before the filter can change which tokens survive. [Numerical example](#12-sampler-chain)

```text
text → tokenizer → IDs → vectors → model layers → next-position logits
                                                       ↓
                              constraints and score transformations in the active runtime
                                      ├─ greedy → maximum-scoring candidate
                                      └─ sampling → distribution → random draw
                                                       ↓
                            selected ID → text continuation → next step
```

Greedy decoding only needs to compare scores, because softmax preserves their order. Random sampling needs probabilities. For filter order and probability recalculation, see the [runtime-specific chain](#12-sampler-chain).
