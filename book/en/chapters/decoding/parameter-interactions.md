# 9. Interactions between decoding parameters {#9}

## 9.1 Combining filters, penalties, and temperature in llama.cpp {#91}

**For this exercise.** Review how [top-P](#23-top-p-nucleus-sampling) and [min-P](#24-min-p) select tokens. A calculator is enough for §9.1. After each filter, renormalize the probabilities. Divide each remaining token’s probability by the total probability of the tokens that survived that filter.

| Combination | What happens in the standard llama.cpp chain |
| --- | --- |
| `temperature=0` and `top_k=1` | With `top_k=1`, only the highest-scoring token at the Top-K stage survives. With `temperature=0`, the decoder picks the highest-scoring token left after the intervening filters. |
| Greedy decoding with [GBNF](#4-grammar-gbnf) | The highest-scoring valid continuation wins. |
| `top_k` and `top_p` | The first one limits the number of candidates. The second one retains the prefix with the desired probability mass. |
| `top_k=1` and `repeat_penalty` | Applying the penalty before top-K can change the winner. |
| [Mirostat](#72-mirostat) and top-K/top-P | The Mirostat branch bypasses the standard chain. |
| Mirostat and grammars | The grammar still determines what is permissible. |
| `top_p` and `min_p` | In the standard order of top-P → min-P, candidates who pass both filters individually remain eligible. |
| Penalties and JSON | A penalty can influence the preference among allowed continuations, including structural tokens. |

**When two ways of choosing a winner disagree.** Suppose `A`, `B`, `C` and `D` have probabilities ½, ¼, ⅛ and ⅛. Enable locally typical sampling with `typical_p = 0.2` and turn off all filters except typical sampling and top-K. Allow the samplers to retain just one candidate. Typical sampling starts with the token whose surprisal is closest to the mean. For `A`, `B`, `C` and `D`, surprisal (−log₂ p) is 1, 2, 3 and 3 bits respectively. Weighting by probability gives a mean of 1.75 bits. `B` is closest at 2 bits (see Appendix A, §2.5 for the calculation).

- With `top_k = 1`, only `A` reaches the typical sampler, so `A` wins.
- With `top_k = 4`, all four tokens reach the typical sampler. `B`’s probability of 0.25 alone exceeds the threshold of 0.2. Only `B` remains. At `temperature = 0`, the decoder selects `B`.

Both runs use the same order of operations. If you disable typical sampling, both settings in this example give `A`.

**Four tokens, two filter orders.** Suppose `A`, `B`, `C` and `D` have probabilities of 0.50, 0.30, 0.15 and 0.05, respectively. Set [top-P](#23-top-p-nucleus-sampling) to 0.60 and [min-P](#24-min-p) to 0.40. Disable all other transformations. Set the minimum number of tokens to keep to one.

| Filter used alone | How the threshold works | Surviving tokens |
| --- | --- | --- |
| Top-P only | In `A`, it’s only 0.50. Together, `A` and `B` add up to 0.80, which is already above 0.60. | `A`, `B` |
| Min-P only | The threshold is equal to 0.40 × 0.50 = 0.20. In `C` and `D`, the probability is below the threshold. | `A`, `B` |

In this example, either filter on its own retains just `A` and `B`. Their original probabilities add up to `0.50 + 0.30 = 0.80`. To bring the sum back to 1, divide each probability by 0.80. This gives `P(A) = 0.625` and `P(B) = 0.375`. Which filter do we apply next?

!!! analogy "Everyday analogy"
    Suppose four dishes get 50, 30, 15 and 5 votes. Remove the last two dishes and their votes. The leading dish now has 50 of the remaining 80 votes, enough to cross the 60% threshold on its own.

In the [standard llama.cpp sampler chain](#12-sampler-chain), min-P follows top-P. Its threshold is `0.40 × 0.625 = 0.25`. If you reverse the order, top-P runs second with a threshold of 0.60.

```{.text .ascii-diagram role="img" aria-label="Starting from A, B, C and D, either first filter retains A and B. After top-P, B passes min-P because 0.375 exceeds 0.25. After min-P, top-P sees A with probability 0.625."}
                  A, B, C, D
                 /          \
          top-P = 0.60      min-P = 0.40
               |                  |
              A, B               A, B
               |                  |
          min-P = 0.40      top-P = 0.60
          B passes          A alone suffices
          0.375 >= 0.25     0.625 >= 0.60
               |                  |
               v                  v
              A, B                A
```

Why does swapping top-P and min-P change whether `B` survives? The ratio of `B`’s probability to the leading token’s probability stays the same, `0.30 / 0.50 = 0.375 / 0.625 = 0.60`. Renormalization therefore leaves the min-P decision about `B` unchanged. Top-P uses cumulative probability. Once `C` and `D` are gone, `A` alone reaches the threshold.

## 9.2 Measuring the effects of decoding settings on model responses {#92}

| Change | Immediate effect | What to measure on the actual task |
| --- | --- | --- |
| Lower a positive temperature | The leader has more mass when there are fixed candidates. | Accuracy and variety of responses |
| Lower top-K or top-P | The available options are reduced when truncation is performed. | Whether required options disappear |
| Raise min-P | The cutoff rises relative to the leading token’s probability | Fraction of steps with only one candidate |
| Add a repetition penalty | Scores change for tokens that have already appeared | Unwanted repetitions and preservation of required fields |

The connectivity, truthfulness, and the proportion of correct labels are measured on the prepared answers. It’s not possible to extract the values of a single parameter from these answers.

---
