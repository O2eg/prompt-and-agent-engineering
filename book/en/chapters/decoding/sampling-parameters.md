# 2. Key sampling parameters {#2-sampling}

## 2.1 Temperature in token selection {#21-temperature}

| Parameter | Type | Range | Effect |
| --- | --- | --- | --- |
| `temperature` | float | 0.0 – 2.0+ | It scales [logits](#logits){.term-link} before choosing a token. |

!!! use-cases "When this helps"
    - Generate several headlines for one article and compare the variety of phrasing.
    - Measure how often a classifier changes its label when given the same review again.

### How temperature changes logits {#_2}

For a positive temperature `T`, the decoder divides each token’s logit by `T` before computing probabilities. In the formula, `logits[i]` is the score of the token at index `i`, and `temperature` is the value of `T`.

```
logits[i] = logits[i] / temperature
```

For example, when T = 0.5, tokens 3 and 2 will be transformed into 6 and 4 respectively. The difference between scores increases from 1 to 2. The lower the positive temperature, the greater the advantage for tokens with the highest scores. Here, we are comparing the same set of candidates. When T = 0, llama.cpp uses greedy selection. When T > 1, the distribution becomes more uniform compared to when T = 1.

### How temperature affects token probabilities {#_3}

| Temperature | The effect when logits are fixed and a set of candidates is selected |
| --- | --- |
| 0 in standard llama.cpp mode | Greedy selection of the highest score |
| Between 0 and 1, exclusive | The leading tokens gain probability |
| 1 | Temperature maintains the original relationships of probabilities. |
| Above 1 | Differences shrink |

The value of the temperature for classification, translation, or free dialogue is determined based on examples from the problem. Changing the temperature when there is only one valid token is pointless.

## 2.2 Top-K - filtering by rank {#22-top-k}

| Parameter | Type | Default value | How to disable it |
| --- | --- | --- | --- |
| `top_k` | int | 40 | 0 or -1 |

For a positive k, Top-K keeps up to k of the highest-scoring tokens still available. Tokens removed by earlier filters stay out.

| top_k | Behavior |
| --- | --- |
| 1 | Only the highest-scoring token at the Top-K stage remains. If you use `temperature = 0` instead, [greedy selection](#greedy-sampling){.term-link} happens later. Filters in between can [change the outcome](#91). |
| 10–40 | Moderate [sampling](#sampling){.term-link} |
| 100+ | Up to k candidates are allowed. The level of restriction depends on the distribution and the vocabulary used. |
| 0 | Disabled |

> **Note.** Top-K ignores the shape of the distribution. The same k can retain almost all the probability mass when a few tokens dominate and very little when the distribution is flat. Compare this with [Min-P](#24-min-p){.term-link} or [Top-P](#23-top-p-nucleus-sampling){.term-link}.

---

## 2.3 Top-P - filtering by cumulative probability (nucleus sampling) {#23-top-p-nucleus-sampling}

| Parameter | Type | Default value | How to disable it |
| --- | --- | --- | --- |
| `top_p` | float (0–1) | 0.95 | 1.0 |

To apply top-P, sort the tokens in descending order of probability. Starting at the top, add the probabilities until the running total reaches or exceeds `p`. **Keep the token that brings the total up to or past the threshold** along with all the tokens before it. Discard the rest.

Suppose three tokens have probabilities 0.6, 0.3 and 0.1. With `top_p = 0.8`, the most likely token alone falls short of the threshold. Adding the second gives `0.6 + 0.3 = 0.9`. We keep both tokens even though their combined probability exceeds 0.8. We can drop the third.

| top_p | Effect |
| --- | --- |
| 1.0 | Top-P keeps the current set intact |
| 0.9–0.95 | To cover at least 90–95% of the current probable mass. |
| 0.5–0.8 | Constrained output |
| &lt;0.5 | Aggressive filtering |

### How top-P and top-K limit the candidate set {#top-p-vs-top-k}

When top_p = 0.9, a leader has a probability of 0.95 of being able to cover the threshold alone. In a uniform distribution, more tokens are needed. Here, it is assumed that the minimum size of the set is 1. The Top-K approach limits the number of candidates from the top end when k is positive.

!!! analogy "Everyday analogy"
    When selecting candidates based on the number of votes they receive, a maximum of five candidates can be selected. Alternatively, one can choose as many candidates as those who have received at least 90% of the votes. In the second case, the number of seats is not known in advance.

---

## 2.4 Min-P - filtering relative to the most likely token {#24-min-p}

| Parameter | Type | Default value | How to disable it |
| --- | --- | --- | --- |
| `min_p` | float (0–1) | 0.05 | 0.0 |

Min-P works with candidates that remain after the previous filters. Tokens whose probability is not less than `min_p` × the probability of being a leader in this set are retained.

!!! misconception "Common misconception"
    “With `min_p = 0.1`, the decoder drops every token below 10% probability.”

    The threshold depends on the leader. If its probability is 0.6, the cutoff is `0.1 × 0.6 = 0.06`. A candidate at 0.08 passes.

### Calculating the min-P threshold {#_4}

Here `candidates` contains the tokens that survived the preceding filters. `P(t)` is the probability of token `t` within this set. Min-P multiplies the largest probability by `min_p`. The result, `threshold`, is the minimum probability a token needs to remain in the set.

```
threshold = min_p * max(P(t) for t in candidates)
candidates = [t for t in candidates if P(t) >= threshold]
```

!!! analogy "Everyday analogy"
    In the competition, only those works that score at least half of the leader’s score are considered eligible for selection. When the maximum score is 80, the threshold is 40. When the maximum score is 60, 30 is sufficient. The threshold for Min-P also changes along with the leader’s score.

### Which tokens survive different min-P thresholds {#_5}

The value of `min_p` determines the proportion of tokens that are leaders. When the setting value is the same, the number of tokens that pass the filter depends on how close their probabilities are to the probability of being a leader.

| min_p | Effect |
| --- | --- |
| 0.0 | Disabled |
| 0.01–0.05 | Light noise filtering |
| 0.05–0.1 | The threshold is between 5% and 10% probability of being a leader. |
| 0.1–0.3 | Aggressive filtering |
| &gt;0.5 | With `min_p = 0.7`, a token survives if its probability is at least 70% of the highest probability. Many tokens may qualify if the scores are close. |

> **Example.** With `min_p = 0.1` and a leading token probability of 0.6, the threshold is 0.06. If the leading token has a probability of 0.2 instead, the same setting gives a threshold of 0.02.

---

If you are configuring another selection method, refer to the [Additional Sampel Reference Guide](#additional-samplers).
