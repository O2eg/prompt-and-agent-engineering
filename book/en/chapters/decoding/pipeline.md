# 1. How decoding works {#1}

## 1.1 The generation pipeline {#11}

At each step, the model returns **[logits](#logits){.term-link}**, scores for the candidate tokens. Three operations matter during generation:

1. Apply biases and any configured score transformations, such as a repetition penalty.
2. If a [grammar](#4-grammar-gbnf) is active, permit only a token compatible with the prefix already generated.
3. Select the next token, update the state, and check the stopping conditions.

This describes the outcome of a step. The common sampler can apply a grammar mask before selection. An optimization first tests the selected token. If it is rejected, the sampler restores the scores, masks the whole candidate set, and selects again. Softmax is computed wherever a particular sampler needs probabilities. [Selection and resampling implementation](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/common/sampling.cpp)

```text
logits → ordinary filter chain and selection ─┐
       ↘ separate Mirostat branch and selection ─┴→ candidate → grammar check
                                                       ├─ allowed  → accept
                                                       └─ rejected → apply the mask and select again
```

The diagram shows validation after a candidate is proposed. If the mask is applied first, selection starts among valid continuations.

## 1.2 The sampler chain {#12-sampler-chain}

In the revision examined here, the default ordinary chain has the following order. Names match the `--samplers` option.

```text
penalties → dry → top_n_sigma → top_k → typ_p → top_p → min_p → xtc → temperature
```

[Top-N-Sigma](#top-n-sigma) uses the spread of the logits. `typ_p` denotes typical sampling. Some stages have no effect at their default settings, for example DRY with a zero multiplier. The application can change the order, model settings can override values, and Mirostat uses a separate branch. [Default order and values](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/common/common.h#L235-L284)

**When does changing the order matter?** For positive T, dividing logits by T preserves their ranking, so it leaves the top-K membership unchanged, all else equal. Top-P depends on probability mass. Suppose two candidates have probabilities 0.60 and 0.40 at T = 1. To reach 0.70, you need both. Apply T = 0.25 first and their probabilities become about 0.835 and 0.165. Now the first candidate alone clears the threshold. If temperature comes after top-P, both candidates survive the filter.

---
