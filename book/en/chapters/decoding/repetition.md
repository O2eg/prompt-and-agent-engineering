# 5. Controlling repetition {#5}

Three penalties use token history within a specified window. They can affect even greedy decoding if they change the ranking before the maximum is selected.

## 5.1 Repeat Penalty {#51-repeat-penalty}

| Parameter | Type | Neutral default |
| --- | --- | --- |
| `repeat_penalty` | float | 1.0 |

For a token in the history window, divide a positive logit by the penalty and multiply a negative logit by it. A factor greater than one lowers the score in both cases.

```python
if token in recent_tokens:
    logit = logit / penalty if logit > 0 else logit * penalty
```

For example, with a factor of 1.2, a logit of 3 becomes 2.5 and −3 becomes −3.6. If another candidate has a logit of 2.8, the penalty can change the winner even at top_k = 1. [Penalty implementation](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/src/llama-sampler.cpp)

| repeat_penalty | Effect |
| --- | --- |
| 1.0 | Disabled |
| 1.0–1.1 | Mild repetition suppression |
| 1.1–1.3 | Common tuning range |
| &gt;1.3 | Aggressive suppression that can disrupt the output |

> **Caution.** A high repeat penalty can discourage necessary tokens such as articles, prepositions, and JSON keys. For structured output, start with `1.0`.
>
> !!! analogy "Everyday analogy"
>     Penalize repetition too strongly and a speaker will start avoiding “I,” “and,” or “in” just because they have already said them. In JSON, tokens containing `{`, `"`, or `:` can be penalized even when the structure requires them. It is like telling a carpenter to stop using nails because one has already been used.

---

## 5.2 Repeat Last N {#52-repeat-last-n}

| Parameter | Type | Default |
| --- | --- | --- |
| `repeat_last_n` | int | 64 |

Sets the history window, measured in tokens, to which the repetition penalty applies.

With `repeat_last_n = 64`, the history contains up to 64 recent tokens. One word can occupy several positions in that window.

| repeat_last_n | Effect |
| --- | --- |
| 0 | Disabled |
| 64 | Standard window |
| 256+ | A wide window, catching repetitions farther apart |
| −1 | Use the working context size |

---

## 5.3 Presence Penalty {#53-presence-penalty}

| Parameter | Type | Range |
| --- | --- | --- |
| `presence_penalty` | float | -2.0 – 2.0 |

Penalizes a token **for appearing at all** in the window. One appearance and ten appearances incur the same penalty.

```
logit[token] -= presence_penalty   (if the token appeared at least once)
```

!!! analogy "Everyday analogy"
    Think of a meeting agenda with a check mark beside each topic already discussed. Bringing a checked topic back up is slightly harder. Discussing the budget ten times still gives it only one check mark, just as a presence penalty is applied once.

---

## 5.4 Frequency Penalty {#54-frequency-penalty}

| Parameter | Type | Range |
| --- | --- | --- |
| `frequency_penalty` | float | -2.0 – 2.0 |

Penalizes a token **in proportion to its number of appearances** in the window.

```
logit[token] -= frequency_penalty * count(token)
```

!!! analogy "Everyday analogy"
    At a copy shop each copy of a page costs two cents. One copy adds two cents to the bill and three add six. With a positive frequency penalty, each occurrence of a token likewise adds the same amount to the deduction. A presence penalty is like a one-time fee for the first copy of each distinct page.

### Comparing repeat, presence, and frequency penalties {#repeat-presence-frequency-penalty}

| Property | [repeat_penalty](#51-repeat-penalty){.term-link} | [presence_penalty](#53-presence-penalty){.term-link} | frequency_penalty |
| --- | --- | --- | --- |
| Method | Scale according to the logit’s sign | Subtract from the logit | Subtract penalty × occurrence count |
| Depends on count once the token has appeared? | No | No | Yes |
| Available in native /completion? | Yes | Yes | Yes |
| Everyday analogy | Reduce the appeal of ordering a dish again | Mark it “ordered before” | Increase the charge each time the same dish is ordered |

Start from neutral settings and vary one coefficient at a time. If several penalties are enabled, their effects combine according to the order of operations.

---
