# From logits to probabilities {#logits-softmax}

## Logits as scores for the next token {#logits}

After the [attention layers](#8-attention-self-attention) and other transformations, the model has a representation of the last position. It uses this representation to compute **logits**, one numerical score for every token in the vocabulary.

A model with a vocabulary of 32,000 tokens produces 32,000 logits at each generation step.

!!! distinction "Commonly confused terms"
    - A **logit** is a candidate’s score before conversion to a probability. It can be negative. With scores of −1 and −4, the first token leads.
    - **Probability** also depends on the competition. After softmax, two equally scored tokens get ½ each. Four equal candidates get ¼ each.

[Softmax](#softmax) converts finite logits into probabilities that sum to 1 and preserves the ranking of candidates. During generation, [temperature](#21-temperature), [logit bias](#71-logit-bias) and [repetition penalties](#51-repeat-penalty) can change the logits themselves. The configuration determines [the order of operations](#12-sampler-chain).

!!! analogy "Everyday analogy"
    Imagine a panel of judges writing down scores of 9.5, 3.2 and −1.7. You can already tell who is ahead. To draw a winner at random with chances based on these scores, you first need to convert the scores into probabilities.

## How softmax turns token scores into probabilities {#softmax}

Softmax converts finite [logits](#logits){.term-link} into positive **probabilities** that sum to 1.

```
P(token_i) = exp(logit_i) / Σ exp(logit_j)
```

The higher the logit, the higher the probability. To find out **how many times as likely** one candidate is as another, divide their probabilities. Every candidate has the same softmax denominator, so it cancels. Consider `A` and `B` with logits of 3 and 2 respectively.

`P(A) / P(B) = exp(3) / exp(2) = exp(3 − 2) = exp(1) ≈ 2.72`.

Adding another candidate with a finite logit increases the denominator. The probabilities of `A` and `B` both fall, yet their ratio stays the same. It depends only on the difference between the two logits.

Adding 7 to every logit multiplies the numerator and every term in the denominator by the same factor, `exp(7)`. The factor cancels, leaving the probabilities unchanged.

!!! analogy "Everyday analogy"
    Suppose Anna has three raffle tickets and Boris has one. Double both ticket counts and their chances of winning remain ¾ and ¼. In softmax, the **exponential of each logit** plays the role of the ticket count. Adding the same constant to every logit multiplies all those counts by the same factor.

For a positive temperature T, the decoder divides each token’s logit by T. For a fixed set of candidates, T < 1 gives the leading candidates a greater advantage, while T > 1 flattens the distribution. As T approaches zero, the probability mass concentrates on the maxima. In a typical llama.cpp configuration, T = 0 selects greedy decoding.

In llama.cpp, the default temperature is set after “top-P”. Moving the temperature before this filter could change which tokens will actually remain in the set. [Numerical example](#12-sampler-chain)

```text
text → tokenizer → IDs → vectors → model layers → logits for the next position
                               constraints and score processing in the runtime
                                       ├─ greedy → highest-scoring candidate
                                       └─ sampling → distribution → random draw
                             chosen ID → more text → next step
```

For greedy selection, it’s sufficient to compare the scores. The softmax function preserves the order of these scores. In case of random selection, probabilities are needed. For details about the order of filters and recalculations of probabilities, see [the specific latency chain](#12-sampler-chain).
