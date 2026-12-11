# Appendix A. Decoding parameters at a glance {#appendix-a}

These values describe common llama.cpp settings at revision `7de1119`. A particular deployment may use model-specific values or server overrides. Generation parameters use native `/completion` field names. Context size is a startup option. [Parameter declarations in the source](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/common/common.h)

| Parameter | Type | Default | Values or guideline | Purpose |
| --- | --- | --- | --- | --- |
| `temperature` | float | 0.8 | 0.0–2.0+ | Scale [logits](#logits){.term-link} |
| `top_k` | int | 40 | 0 (off) and positive integers | Rank cutoff |
| `top_p` | float | 0.95 | 0.0 – 1.0 | Nucleus [sampling](#sampling){.term-link} |
| `min_p` | float | 0.05 | 0.0–1.0 | Cutoff relative to the leader |
| `typical_p` | float | 1.0 | 0.0 – 1.0 | Typical sampling |
| [`top_n_sigma`](#top-n-sigma) | float | −1 | n ≤ 0 disables | Threshold based on the standard deviation of logits |
| `repeat_penalty` | float | 1.0 | 1 disables, values above 1 discourage repetition | Token repetition penalty |
| `repeat_last_n` | int | 64 | 0 disables, −1 uses the context size | History window in tokens |
| `presence_penalty` | float | 0.0 | −2.0 to 2.0 | Presence penalty |
| `frequency_penalty` | float | 0.0 | −2.0 to 2.0 | Frequency penalty |
| `mirostat` | int | 0 | 0, 1, 2 | [Mirostat](#72-mirostat){.term-link} mode |
| `mirostat_tau` | float | 5.0 | Bits per token | Target average surprise |
| `mirostat_eta` | float | 0.1 | 0.0–1.0 | Adaptation rate |
| `seed` | int | −1 | −1 for random initialization | Initial state for the pseudorandom number generator |
| `n_predict` | int | −1 | −1 removes this limit | Maximum new tokens. Other stopping conditions still apply. |
| `stop` | String array | [] | — | Stop sequences |
| `grammar` | string | "" | — | [GBNF](#4-grammar-gbnf){.term-link} grammar |
| `logit_bias` | Array of pairs | `[]` | ID with a numeric bias or `false` | Adjust a score or forbid a token |
| `dry_multiplier` | float | 0.0 | 0.0–∞ | [DRY](#73-dry-dont-repeat-yourself){.term-link} penalty |
| `xtc_threshold` | float | 0.1 | 0.0–1.0 | XTC threshold |
| `xtc_probability` | float | 0.0 | 0.0–1.0 | XTC probability |
| `dynatemp_range` | float | 0.0 | 0.0–∞ | Dynamic temperature range |
| `n_ctx` (CLI `--ctx-size`) | int | 0 | 0 uses the model’s value | Working context size |

---

## Additional ways to select a token {#additional-samplers}

These parameters are handy when reproducing an existing configuration or running a specific experiment. For a baseline comparison, start with [temperature and candidate cutoffs](#2-sampling).

### Dynamic temperature {#dynamic-temperature}

In `llama.cpp`, dynamic temperature adapts to the entropy of the current distribution.

| Parameter | Purpose |
| --- | --- |
| `dynatemp_range` | Range of variation around the base temperature |
| `dynatemp_exponent` | Exponent of the adaptation curve |

Temperature falls for sharply concentrated distributions and rises for more uncertain ones. The aim is to preserve predictable choices while allowing more variety at ambiguous steps.

!!! analogy "Everyday analogy"
    A cook follows exact proportions when making cake batter but improvises when decorating the cake. Dynamic temperature similarly tightens selection when one choice stands out and loosens it when several look plausible.

---

## 2.2a. Top-N-Sigma and logit spread {#top-n-sigma}

[Top-K](#22-top-k) sets a maximum number of candidates. In `top_n_sigma`, n counts standard deviations. In the revision examined, llama.cpp finds the maximum logit and the standard deviation σ over available logits, skipping values already masked to `−∞`. For n > 0, it retains candidates **at or above `max_logit − n × σ`**. For n ≤ 0, this stage has no effect. The default is n = −1. [Top-N-Sigma implementation](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/src/llama-sampler.cpp#L3210-L3246)

Take logits `[4, 3, 2, 1, 0]`. Their mean is 2 and the standard deviation is `√((4 + 1 + 0 + 1 + 4) / 5) = √2 ≈ 1.41`. Each row below independently applies one setting to this same input.

| Setting | Selection rule | Surviving logits |
| --- | --- | --- |
| `top_n_sigma = 1` | Cutoff `4 − 1.41 ≈ 2.59` | 4 and 3 |
| `top_n_sigma = 2` | Cutoff `4 − 2 × 1.41 ≈ 1.17` | 4, 3, and 2 |
| `top_k = 2` | Two highest-ranked positions | 4 and 3 |

A larger positive n lowers the cutoff. With five equal logits, σ = 0 and `top_n_sigma = 1` retains all five. At `top_k = 2`, only two positions survive. [Top-P](#23-top-p-nucleus-sampling) offers another criterion based on cumulative probability mass.

!!! analogy "Everyday analogy"
    **Choosing a relay team.** A coach can take exactly the two fastest runners. Another option is to take everyone within a margin of the leader, with the margin based on the spread of today’s times. If all runners tie, the second rule admits everyone. In the sampler, a larger logit is a better result, and n controls how far behind the leader a candidate may be.

---

## 2.5 Typical Sampling (Locally Typical Sampling) {#25-typical-sampling-locally-typical-sampling}

| Parameter | Type | Default | Disable with |
| --- | --- | --- | --- |
| `typical_p` | float (0–1) | 1.0 | 1.0 |

Retain tokens whose **surprisal** (−log P) is near the entropy of the distribution. The aim is to select candidates that carry roughly the expected amount of information rather than defaulting to either extreme.

!!! analogy "Everyday analogy"
    In a story, “and” may be unsurprisingly ordinary, while “hippocrocodile” could feel wildly out of place. Typical [sampling](#sampling){.term-link} favors a middle degree of surprise, like a mystery that has unexpected turns while remaining easy to follow.

| typical_p | Effect |
| --- | --- |
| 1.0 | Disabled |
| 0.9–0.99 | Light filtering of atypical tokens |
| 0.5–0.8 | Noticeable restriction |
| &lt;0.5 | Aggressive filtering |

> **In practice.** Typical sampling can suit natural prose. It can conflict with tasks such as code or JSON generation where a highly predictable token may be exactly what is needed.

---

## 2.6 Tail-free sampling (historical parameter) {#26-tail-free-sampling-tfs}

Tail-free sampling estimates where the descending probability sequence enters its tail and cuts it off. Older configurations may specify `tfs_z`. This sampler is absent from the common llama.cpp CLI in the revision examined. When porting an old preset, check the supported stages in your build’s `--help` output.

---

## 2.7 XTC (Exclude Top Choices) {#27-xtc-exclude-top-choices}

| Parameter | Type | Default |
| --- | --- | --- |
| `xtc_threshold` | float | 0.10 |
| `xtc_probability` | float | 0.0 (off) |

When XTC triggers and several candidates clear the threshold, it removes the most probable candidates in that group while keeping at least one member. If only one token clears the threshold, there is nothing to exclude under this rule.

!!! analogy "Everyday analogy"
    In a quiz game the host sometimes asks the team to set aside the most obvious of several popular guesses. A less popular guess stays in play and still needs checking. If just one guess qualifies as popular, the rule leaves it alone. XTC similarly changes the candidates available for the next token.

    **Experimental sampler.** Unsuitable settings can sharply reduce quality. Test the effect on your own task.

---
