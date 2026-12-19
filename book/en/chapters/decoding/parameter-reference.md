# Appendix A. Quick reference for llama.cpp decoding parameters {#appendix-a}

These defaults refer to llama.cpp revision `7de1119`. Model settings and server overrides may change the values in a particular run. The table covers generation fields for the native `/completion` endpoint and settings for the execution context. [Parameter definitions in the source code](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/common/common.h)

| Parameter | Type | Default | Values or guidelines | Purpose |
| --- | --- | --- | --- | --- |
| `temperature` | float | 0.8 | 0.0 – 2.0+ | When T > 0, divide the [logits](#logits){.term-link} by T. When T = 0, make a greedy choice. |
| `top_k` | int | 40 | 0 (off) to ∞ | Keeps up to k tokens with the highest scores |
| `top_p` | float | 0.95 | 0.0 – 1.0 | It selects the most likely tokens for [sampling](#sampling){.term-link}, until the total probability reaches p. |
| `min_p` | float | 0.05 | 0.0 – 1.0 | It specifies the minimum probability of a token as a fraction of the probability of a leader. |
| `typical_p` | float | 1.0 | 0.0 – 1.0 | Ranks tokens with surprisal closest to the mean first |
| [`top_n_sigma`](#top-n-sigma) | float | −1 | n ≤ 0 disables it | Cutoff based on the standard deviation of logits |
| `repeat_penalty` | float | 1.0 | 1 disables it, values above 1 discourage repetition | Penalty for repeating a token |
| `repeat_last_n` | int | 64 | 0 disables it, −1 uses the context size | How many of the last tokens should be taken into consideration when calculating the penalty for repeated violations? |
| `presence_penalty` | float | 0.0 | 0 disables it | [Adjust the logit once if the token appears in the history window](#53-presence-penalty) |
| `frequency_penalty` | float | 0.0 | 0 disables it | [Adjust the logit for each occurrence of the token in the history window](#54-frequency-penalty) |
| `mirostat` | int | 0 | 0, 1, 2 | [Mirostat](#72-mirostat) mode{.term-link} |
| `mirostat_tau` | float | 5.0 | Bits per token | Target average surprisal |
| `mirostat_eta` | float | 0.1 | 0.0 – 1.0 | How quickly does Mirostat respond to any deviation of a token’s target value from the expected value? |
| `seed` | int | −1 | −1 for a random seed | Initial state of the generator for generating pseudo-random numbers |
| `n_predict` | int | −1 | −1 removes this limit | Maximum number of new tokens. Other stopping conditions still apply. |
| `stop` | string\[\] | \[\] | - | Lines that, when encountered in the text, cause the server to stop generating the content. |
| `grammar` | string | "" | - | Rules for acceptable responses in the [GBNF](#4-grammar-gbnf) format{.term-link} |
| `logit_bias` | Array of pairs | `[]` | Token ID paired with a numeric bias or `false` | Adjust the score or exclude the token |
| `dry_multiplier` | float | 0.0 | 0.0 – ∞ | The severity of the penalty [DRY](#73-dry-dont-repeat-yourself){.term-link} for repeating the sequence of tokens |
| `xtc_threshold` | float | 0.1 | 0.0 – 1.0 | The threshold probability of a token for selecting candidates using the XTC filter |
| `xtc_probability` | float | 0.0 | 0.0 – 1.0 | The probability of applying the XTC filter at the current step |
| `dynatemp_range` | float | 0.0 | 0.0 – ∞ | The range of temperature changes, depending on the entropy of the distribution of tokens |
| `n_ctx` (CLI `--ctx-size`) | int | 0 | 0 uses the model’s context size | Context window in tokens |

---

## Distribution entropy and other ways to select tokens {#additional-samplers}

Here, we have gathered the parameters that may be useful for reproducing someone’s configuration or conducting a separate experiment. For basic comparisons, it’s sufficient to use [temperature and selection thresholds](#2-sampling).

**How predictable is the next token?** A token with probability p has a surprisal of `−log₂ p` bits. **Entropy** is the expected surprisal across all possible next tokens. Multiply each token’s surprisal by its probability and add the results.

| Probabilities | Per token | Entropy |
| --- | --- | --- |
| `P(A) = 1` | −log₂ 1 = 0 bits | 1 × 0 = 0 bits |
| `P(A) = ½`, `P(B) = ½` | −log₂ ½ = 1 bit | ½ × 1 + ½ × 1 = 1 bit |

If the only token `A` has a probability of 1, then the next token is already known. If two tokens have equal probabilities, then one bit is sufficient to identify one of them. Even when the entropy is zero, the answer can still be incorrect. For example, the grammar might only allow for a single valid token.

!!! analogy "Everyday analogy"
    Imagine that you randomly draw a ball from a bag. If all the balls are white, then the color is known in advance. If there are an equal number of white and blue balls, then one simple answer, either “yes” or “no”, is sufficient to determine the color of the ball. This distinction corresponds to 0 and 1 bits in the table.

### How dynamic temperature changes during sampling {#dynamic-temperature}

In `llama.cpp`, dynamic temperature is supported. This feature allows the value to be adjusted according to the entropy of the current distribution.

| Parameter | Purpose |
| --- | --- |
| `dynatemp_range` | Range around the base temperature |
| `dynatemp_exponent` | Exponent of the adaptation curve |

For two candidates, the maximum entropy is equal to 1 bit. In general, for n candidates, the maximum value is equal to `log₂ n` bits. If there are multiple candidates, [llama.cpp divides the entropy by this maximum value](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/src/llama-sampler.cpp#L2153-L2171). The closer the resulting fraction is to 1, the closer the temperature is to the upper limit of the range under standard exponent settings. If there is only one candidate left, then any change in temperature will no longer affect the choice made.

---

## 2.2a. Top-N-Sigma and the spread of logits {#top-n-sigma}

[Top-K](#22-top-k) specifies the maximum number of candidates. In `top_n_sigma`, the parameter n represents the number of standard deviations. In llama.cpp, on commit `7de1119`, the sampler finds the maximum logit and the standard deviation σ for the available logits. The already masked values `−∞` are ignored. For n > 0, candidates with a score **not less than `max_logit − n × σ`** are retained. When n ≤ 0, this stage does nothing. By default, n = -1. [Implementation of Top-N-Sigma in llama.cpp](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/src/llama-sampler.cpp#L3210-L3246)

Take the logits `[4, 3, 2, 1, 0]`. Their mean is 2 and their standard deviation is `√((4 + 1 + 0 + 1 + 4) / 5) = √2 ≈ 1.41`. The three settings below are independent alternatives for the same decoding step. Apply each to the original array.

| Configuration | Selection rule | Remaining logits |
| --- | --- | --- |
| `top_n_sigma = 1` | Threshold `4 − 1.41 ≈ 2.59` | 4 and 3 |
| `top_n_sigma = 2` | Threshold `4 − 2 × 1.41 ≈ 1.17` | 4, 3 and 2 |
| `top_k = 2` | The two highest-ranked positions | 4 and 3 |

A larger positive n lowers the threshold. For example, five identical logits have σ = 0, so all five survive `top_n_sigma = 1`. With `top_k = 2`, only two positions remain. [Top-P](#23-top-p-nucleus-sampling) uses a different criterion, cumulative probability.

!!! analogy "Everyday analogy"
    **Selection for the relay.** The coach can choose exactly two of the fastest runners. Another option is to select all those who are behind the leader by no more than the difference in results calculated based on today’s race results. If everyone arrives at the same time, the second rule will exclude the entire group from being selected. In a sample set, a high result corresponds to a large logit value, and n determines the allowable deviation from the leader.

---

## 2.5 Locally typical sampling {#25-typical-sampling-locally-typical-sampling}

| Parameter | Type | Default value | How to disable it |
| --- | --- | --- | --- |
| `typical_p` | float (0–1) | 1.0 | 1.0 |

Typical sampling compares each token’s **surprisal** with the [entropy of the distribution](#additional-samplers). It sorts tokens by the absolute difference, smallest first. Starting at the top of that list, the sampler adds probabilities until it reaches `typical_p`. With two equally likely tokens, each token’s surprisal equals the entropy. They are equally typical by this measure. [Implementation in llama.cpp](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/src/llama-sampler.cpp#L1917-L1965)

**Can the second most likely token rank first by typicality?** Suppose `A`, `B`, `C` and `D` have probabilities ½, ¼, ⅛ and ⅛. For example, `B` has surprisal `−log₂(¼) = 2` bits. In order, the four tokens have surprisal values of 1, 2, 3 and 3 bits. Take the probability-weighted average.

`H = ½ × 1 + ¼ × 2 + ⅛ × 3 + ⅛ × 3 = 1.75` bits.

| Token | Probability | Surprisal in bits | Distance from H in bits |
| --- | ---: | ---: | ---: |
| `A` | ½ | 1 | 0.75 |
| `B` | ¼ | 2 | 0.25 |
| `C` | ⅛ | 3 | 1.25 |
| `D` | ⅛ | 3 | 1.25 |

Token `B` has the surprisal closest to the mean, so typical sampling considers it first. With `typical_p = 0.2`, its probability of 0.25 already reaches the threshold. If the settings permit a single candidate, selection stops there. The most probable token, `A`, never makes the shortlist.

!!! analogy "Everyday analogy"
    Suppose you record your commute for 10 days. It takes 20 minutes on 5 days, 30 minutes on 3 days and 55 minutes on 2 days. The most common trip takes 20 minutes, but the average is 30 minutes. Typical sampling follows a similar distinction. It ranks tokens by how close their surprisal is to the probability-weighted average surprisal.

| typical_p | Effect |
| --- | --- |
| 1.0 | Disabled |
| 0.9–0.99 | Light filtering of atypical tokens |
| 0.5–0.8 | Substantial restriction |
| &lt;0.5 | Aggressive filtering |

> If a specific label is important, check whether its first token meets the threshold of typicality. Even the most likely candidate may still fail to meet the threshold.

---

## 2.6 Trimming the tail of the distribution (tail free sampling, legacy parameter) {#26-tail-free-sampling-tfs}

Tail Free Sampling determines where the decreasing probability sequence transitions into a “tail” and eliminates it from the analysis. In older configurations, the parameter `tfs_z` is used. In the verified version of the general CLI llama.cpp, this sampler is not present. When transferring an old configuration, make sure to compare the supported stages with the output of `--help` for your build.

---

## 2.7 How XTC removes the most likely tokens (Exclude Top Choices) {#27-xtc-exclude-top-choices}

| Parameter | Type | Default value |
| --- | --- | --- |
| `xtc_threshold` | float | 0.10 |
| `xtc_probability` | float | 0.0 (off) |

When XTC is activated and several candidates meet the threshold, the algorithm eliminates the most likely candidates from this group, leaving at least one candidate in the group. If only one token has met the threshold, then you don’t need to exclude it according to this rule.

**XTC - an experimental sampler.** Compare the responses of the model with and without XTC for the same queries. For example, if you want to obtain more diverse formulations, also check whether the original facts are still preserved in those formulations.

---
