# 5. Controlling repetition in model responses {#5}

Repetition penalties (`repeat_penalty`, `presence_penalty` and `frequency_penalty`) depend on which tokens have appeared recently. If a penalty changes the ranking before the decoder chooses the highest score, it can change the outcome even with greedy decoding.

!!! use-cases "When this helps"
    - Check whether you can reduce repeated paragraphs in a long answer.
    - Find out why a stronger penalty makes the model rename variables on subsequent references.

## 5.1 Penalizing repeated tokens (repeat penalty) {#51-repeat-penalty}

**For this exercise.** Below is a snippet of the calculation. To execute it in Python 3, enter `token, recent_tokens, logit, penalty = 7, [7, 9], -3, 1.2` before the calculation. Then, after the calculation, type `print(logit)`. Next, replace 7 in the list with 8, and check whether the penalty is still valid.

| Parameter | Type | Neutral default |
| --- | --- | --- |
| `repeat_penalty` | float | 1.0 |

If a token has already appeared in the history window, the algorithm divides its positive logit by the `repeat_penalty` coefficient. The negative logit is then multiplied by this coefficient. When the coefficient is greater than one, both operations reduce the score.

```python
if token in recent_tokens:
    logit = logit / penalty if logit > 0 else logit * penalty
```

For example, when the coefficient is 1.2, the logit of 3 becomes 2.5, and the logit of -3 becomes -3.6. If another candidate has a logit of 2.8, the penalty can change the winner, even when top_k is 1. [Implementation of penalties](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/src/llama-sampler.cpp)

The ranges below are just guidelines for the first attempts. The effectiveness of this effect depends on the logits of the specific model, as well as on the text that needs to be continued from that model.

| repeat_penalty (p) | Expected effect |
| --- | --- |
| 1.0 | Disabled |
| 1.0 &lt; p ≤ 1.1 | Mild repetition suppression |
| 1.1 &lt; p ≤ 1.3 | Stronger repetition suppression |
| p &gt; 1.3 | Aggressive suppression can break the output |

> To achieve a structured output, start with `repeat_penalty = 1.0`. The penalty applies to the token’s ID. In JSON format, a single dot can have a different ID than a double dot with quotes. A high penalty can prevent the repetition of the desired key.

---

## 5.2 How far back to look for repetitions (repeat last N) {#52-repeat-last-n}

| Parameter | Type | Default value |
| --- | --- | --- |
| `repeat_last_n` | int | 64 |

The parameter `repeat_last_n` determines how many of the last tokens of the text should be considered when calculating the penalty for repetitions.

When `repeat_last_n = 64`, the history contains up to 64 last tokens. A single word can occupy several positions within this window.

| repeat_last_n | Effect |
| --- | --- |
| 0 | Disabled |
| 64 | Default window |
| 256+ | A wide window prevents repetitions at large scales. |
| −1 | Use the active context size |

---

## 5.3 Penalizing tokens that have already appeared (presence penalty) {#53-presence-penalty}

| Parameter | Type | Example values |
| --- | --- | --- |
| `presence_penalty` | float | −0.5, 0, 0.5 |

If a token occurs anywhere in the history window, the decoder subtracts `presence_penalty` from its logit **once**. A positive value lowers the score, a negative value raises it and zero disables the penalty. The [llama.cpp CLI at revision `7de1119`](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/common/arg.cpp#L2096-L2115) checks that `presence_penalty` and `frequency_penalty` are finite numbers. An API may impose additional limits.

```
logit[token] -= presence_penalty   (if the token has appeared at least once)
```

---

## 5.4 Penalizing tokens by frequency (frequency penalty) {#54-frequency-penalty}

| Parameter | Type | Example values |
| --- | --- | --- |
| `frequency_penalty` | float | −0.5, 0, 0.5 |

With `frequency_penalty`, the decoder subtracts an amount **proportional to the number of occurrences** in the window. Suppose a token appears three times and has a logit of 4. A coefficient of 0.5 gives `4 − 3 × 0.5 = 2.5`. A coefficient of −0.5 gives `4 − 3 × (−0.5) = 5.5`, encouraging repetition.

```
logit[token] -= frequency_penalty * count(token)
```

!!! analogy "Everyday analogy"
    Suppose each copy of a page costs 2 rubles in the copycenter. One copy of this page will add 2 rubles to the total cost, and three copies will add 6 rubles. In other words, with a positive frequency penalty, every occurrence of a token adds the same amount to the deduction. For comparison, the presence penalty is similar to the fee for the first copy of each new page.

### Comparing repeat, presence, and frequency penalties {#repeat-presence-frequency-penalty}

| Property | [repeat_penalty](#51-repeat-penalty){.term-link} | [presence_penalty](#53-presence-penalty){.term-link} | frequency_penalty |
| --- | --- | --- | --- |
| Method | Scaling based on the sign of the logit | Subtraction from the logit | Subtract the penalty times the number of occurrences |
| Depends on the count? | No | No | Yes |
| When discouraging repetition | Reduce the attractiveness of the already ordered dish | A check mark for “ordered before” | A surcharge for each previous order of the dish |

When selecting penalties for repeated actions, start with neutral values (`repeat_penalty = 1`, `presence_penalty = 0`, `frequency_penalty = 0`). Adjust each coefficient individually. If penalties are applied simultaneously, their effects are summed together, taking into account the order in which they are applied.

---
