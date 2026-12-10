# 9. Parameter interactions {#9}

## 9.1 Combining parameters {#91}

| Combination | What happens in the ordinary llama.cpp chain |
| --- | --- |
| `temperature=0` and `top_k=1` | Either setting is sufficient to choose a leader in the standard order. |
| Greedy and [GBNF](#4-grammar-gbnf) | Choose the leader among valid continuations. |
| `top_k` and `top_p` | The first caps the count. The second keeps the shortest leading list with sufficient probability mass. |
| `top_k=1` and `repeat_penalty` | Applying the penalty before top-K can change the winner. |
| [Mirostat](#72-mirostat) and top-K/top-P | The Mirostat branch bypasses the ordinary chain. |
| Mirostat and a grammar | The grammar still determines validity. |
| `min_p` and `top_p` | Applying the filters in sequence can leave fewer candidates than applying either alone. |
| Penalties and JSON | A penalty can shift preferences among permitted continuations, including structural tokens. |

## 9.2 Measuring the effect on answers {#92}

| Change | Immediate effect | What to measure on the task |
| --- | --- | --- |
| Lower a positive temperature | With fixed candidates, more mass goes to the leader | Fraction of correct labels and diversity of answers |
| Lower top-K or top-P | The available set shrinks when the cutoff takes effect | Whether needed alternatives disappear |
| Raise min-P | Raise the cutoff relative to the leader’s probability | Fraction of steps with only one candidate |
| Add a repetition penalty | Change scores for previously seen tokens | Unwanted repeats and preservation of required fields |

Measure coherence, factual accuracy, and classification accuracy on complete answers. No single parameter value determines those properties.

---
