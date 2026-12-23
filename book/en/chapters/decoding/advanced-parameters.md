# 7. Reference guide to specialized decoding parameters {#7}

## 7.1 Adjusting the score of a specific token (logit bias) {#71-logit-bias}

| Parameter | Type | Purpose |
| --- | --- | --- |
| `logit_bias` | Array of pairs | In the native `/completion` method, the pair `[token_id, bias]` changes the score of the token. The pair `[token_id, false]` disables the token. |

The `logit_bias` parameter adds an offset to the score of a specified token before the decoder [chooses a continuation](#sampling).

```
logit[token_id] += bias_value
```

| Bias | Effect | Everyday example |
| --- | --- | --- |
| Large positive value | Raises the score of an allowed token | A product on prominent display |
| +5..+10 | Strong preference | Milk on prominent display at a discount |
| +1..+3 | Mild preference | Milk a little closer to the checkout |
| 0 | No change | The usual shelf |
| -1..-3 | Mild suppression | Milk on a high shelf, just out of easy reach |
| `false` in the native API | Excludes the token | The product is off the shelf |

The numerical identifier of the token for setting `logit_bias` depends on the tokenizer used in the model. For example, `"logit_bias": [[123, -2.0]]` reduces the score of the token 123. The same word can be represented by multiple tokens, or it can have a variant with a space at the beginning. [Parameter format in llama-server](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/tools/server/README.md)

!!! misconception "Common misconception"
    “Banning one token ID makes a word impossible to generate.”

    The ban covers one ID. Check how the tokenizer splits the word at the start of a line, after a space and after punctuation. If other allowed tokens can spell it, the word can still appear.

---

## 7.2 How Mirostat controls average token surprisal {#72-mirostat}

Mirostat uses feedback to adapt the sampling process. After choosing a token, it compares the token’s surprisal `−log₂ p` with the target average `tau` and adjusts the threshold. An average of 5 bits per token corresponds to a perplexity of `2⁵ = 32`. That’s a target over many steps. A single short response can differ considerably. [Basu et al., Mirostat](https://arxiv.org/abs/2007.14966)

| Parameter | Type | Purpose |
| --- | --- | --- |
| `mirostat` | int | Mode (0 = off, 1 = v1, 2 = v2) |
| `mirostat_tau` | float | The target average surprisal is, by default, 5 bits per token. |
| `mirostat_eta` | float | Adaptation rate (0.1) |

### Comparing Mirostat v1 and v2 {#mirostat-v1-vs-v2}

- **v1** evaluates the form of distribution and selects the number of candidates, k.
- **v2** applies a surprisal threshold to the candidates and updates that threshold after each selection.

**Which probability drives the update?** In llama.cpp, Mirostat v2 renormalizes the probabilities of the remaining tokens after filtering. The update uses the selected token’s probability in that new distribution. Suppose two tokens start with probabilities of 0.75 and 0.25. If only the first survives, its probability becomes `0.75 / 0.75 = 1`. The surprisal used for the update is then `−log₂ 1 = 0` bits.

### How Mirostat interacts with other llama.cpp samplers {#_10}

In the common sampler, when `mirostat = 1` or `2`, a separate branch is created called “temperature → MiroStat”. The usual sequence of operations involving top-K, top-P, and min-P is not performed in this branch. With an active grammar, the validity of the token is still checked. With strict restrictions, the choice can be limited to just one option. [Construction of both branches](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/common/sampling.cpp)

---

## 7.3 Penalizing repeated token sequences (DRY, Don't Repeat Yourself) {#73-dry-dont-repeat-yourself}

| Parameter | Type | Purpose |
| --- | --- | --- |
| `dry_multiplier` | float | Penalty multiplier (0 = off) |
| `dry_base` | float | Base of the exponential penalty (1.75) |
| `dry_allowed_length` | int | The length of the repetition that does not result in a penalty |
| `dry_penalty_last_n` | int | Lookback window |
| `dry_sequence_breakers` | Array of strings | The coincidence ends at the separator, for example, when translating a line of text. The separator can occupy several tokens. |

!!! distinction "Commonly confused terms"
    - **[Repeat Penalty](#51-repeat-penalty){.term-link}** adjusts a single token’s score if it appeared in the specified history window.
    - **DRY** detects repeated token sequences (n-grams). With `dry_base` above one, the penalty for extending a match grows exponentially with its length.

Test each penalty separately on an answer that needs the product name several times but the shipping terms paragraph only once. Count paragraph repetitions and check that every required mention preserves the exact product name.

!!! analogy "Everyday analogy"
    The editor notices the word “why” appearing several times on the page. It can be appropriate in various sentences. If the author starts a long sentence with “why exactly on this day”, the editor will notice the repetition of this word throughout the sentence. In this way, DRY takes into account the length of repeated sequences.

---

## 7.4 Penalties for repeated newline tokens {#74-penalties-n-}

The command-line interface of llama.cpp with the commit hash `7de1119` does not have the `no_penalize_nl` flag. If line breaks are required by the format, consider using them in the grammar. If DRY should stop searching for repeated segments at the end of a line, use `dry_sequence_breakers`. This setting relates to DRY.

---
