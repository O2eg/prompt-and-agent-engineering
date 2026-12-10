# Part 1. How a language model works {#i}

## 1. Transformer {#1-transformer}

Many language models use the Transformer architecture. In a classical autoregressive transformer, a causal mask lets each position use information from itself and the preceding text. When processing the prompt, the model can compute several positions in parallel. Other architectures exist, including Mamba, which uses state space models. [Transformer](https://arxiv.org/abs/1706.03762), [Mamba](https://arxiv.org/abs/2312.00752)

!!! analogy "Everyday analogy"
    Imagine reading a mystery novel. A reader with only a short running summary might lose track of an early clue. A reader who can flip back through the pages can connect a clue in chapter one to an event in chapter twenty. Attention gives a transformer access to earlier positions in its available context.

At the input, tokens receive vector representations called [embeddings](#6-embedding). In a typical transformer block, [self-attention](#8-attention-self-attention) shares information across accessible positions. A feed-forward network (FFN) then transforms each position’s representation. The blocks also use residual connections and normalization.

---

## 2. Token / Subword {#2-token-subword}

A model processes **tokens**, pieces of text that can represent a word, part of a word, punctuation, or a single character.

A tokenizer might split the Russian word “непредсказуемость” (unpredictability) into `не` + `пред` + `сказ` + `у` + `емость`, or the English word “unhappiness” into `un` + `h` + `appiness`. Actual splits depend on the tokenizer and can cut across grammatical word parts. Short, common words such as “the” or the Russian “и” may fit in a single token.

!!! analogy "Everyday analogy"
    Think of a box of LEGO bricks. You can build many shapes from a limited set of pieces. In the same way, a vocabulary of reusable pieces can represent even unfamiliar words without storing a separate entry for every possible word.

**Where it matters.** A [context window](#11-context-window){.term-link} is measured in tokens, generation speed in tokens per second, and many APIs charge per token.

---

## 3. Tokenizer / Tokenization {#3-tokenizer-tokenization}

A **tokenizer** converts text into a sequence of token IDs. Several models can share a tokenizer. Changing the vocabulary or the splitting rules can produce a different sequence for exactly the same text.

!!! analogy "Everyday analogy"
    People accustomed to different languages, such as Japanese and Russian, may break the same sounds into different units. Tokenizers likewise follow their own rules for dividing text.

**In practice.** Count with the tokenizer of the model you plan to use. The same prompt can take different numbers of tokens in GPT-4 and Llama, and can fit in one model’s context window while exceeding the other’s.

---

## 4. BPE (Byte Pair Encoding) {#4-bpe-byte-pair-encoding}

Byte-pair encoding (BPE) is a widely used tokenization algorithm. During vocabulary training, it repeatedly merges frequent adjacent pairs of units. The initial units can be characters or bytes.

!!! analogy "Everyday analogy"
    Imagine inventing a shorthand. You start by writing every letter. When “th” keeps appearing, you give it a single symbol. Later, you do the same for “the.” Over time, you accumulate shortcuts for common sequences. BPE learns such combinations from text.

**In practice.** A frequent sequence in a tokenizer’s training data may have its own token. To compare Russian prose with Python code, feed both actual strings to the same tokenizer and count the resulting IDs. [BPE for rare words](https://aclanthology.org/P16-1162/)

---

## 5. BOS / EOS / PAD tokens {#5-bos-eos-pad-tokens}

A tokenizer may reserve special tokens:

- **BOS** (beginning of sequence) marks where the input starts.
- **EOS** (end of sequence) marks the end of a sequence. A runtime may also stop at a separate end-of-turn marker.
- **PAD** (padding) fills unused positions so that sequences in a batch can have the same length.

!!! analogy "Everyday analogy"
    Raising a hand before speaking is like BOS. Saying “I’m finished” is like EOS. Leaving blank lines so every worksheet has the same length is like PAD.

The set of special tokens depends on the tokenizer and chat template. Generation can also end at the output-token limit or another stopping condition, even without EOS.

---

## 6. Embedding {#6-embedding}

An input **token embedding** is a learned vector looked up by token ID. Subsequent layers transform it using the surrounding context. For document retrieval, an [embedding model](#41a-embedding-models) produces a vector for a whole query or passage. How well vector proximity reflects the meaning you care about depends on training and the similarity metric.

!!! analogy "Everyday analogy"
    Each product has a description. To compare two shopping baskets, you need a description of each basket as a whole. A catalog of individual items alone cannot tell you whether the baskets serve the same purpose.

---

## 7. Positional Encoding {#7-positional-encoding}

Token order changes meaning. The original Transformer adds positional vectors to the input embeddings. Other architectures encode position directly in the attention calculation.

!!! analogy "Everyday analogy"
    Imagine a stack of loose pages. Page numbers tell you how to put the story back in order. Positional information gives a model a way to distinguish the same tokens in different orders.

**Example.** RoPE rotates query and key vectors (Q and K) according to position. Long-context scaling settings depend on the model. [RoFormer](https://arxiv.org/abs/2104.09864)

---

## 8. Attention / Self-Attention {#8-attention-self-attention}

Attention lets the representation of one token draw on other tokens in its context, with different weights for different positions.

In “Anna went to the store. She bought milk,” the representation at “she” can draw on the earlier name “Anna.”

!!! analogy "Everyday analogy"
    At a crowded party you can follow one conversation and still notice someone saying your name across the room. In attention, the accessible context is available, but different parts contribute by different amounts.

**A simplified calculation.** The current position’s query Q is compared with keys K at accessible positions. After scaling, masking, and softmax, the resulting weights are applied to the values V. In a causal decoder, the mask hides future positions.

---

## 9. Multi-Head Attention {#9-multi-head-attention}

Multiple attention heads learn different projections and compute relationships between positions in parallel. The layer combines their outputs. A head may develop a pattern, such as attending to the preceding word, without having been assigned a specific job like checking grammar.

!!! analogy "Everyday analogy"
    Photographs of a table from several angles reveal details that one view might hide. What you can distinguish depends on the angle.

**Connection to the [KV cache](#10-kv-cache).** In ordinary multi-head attention, each query head has its own K and V heads. Grouped-query attention (GQA) shares a K/V pair among several query heads. Multi-query attention (MQA) uses one such pair per layer. [Ainslie et al., GQA](https://arxiv.org/abs/2305.13245)

---

## 10. KV Cache {#10-kv-cache}

An attention layer stores the keys (K) and values (V) it has computed for earlier positions. At the next step, the new query can use those arrays alongside the current position’s data. This saves recomputing the earlier keys and values. The implementation determines the cache layout and numerical precision.

!!! analogy "Everyday analogy"
    An estimator adds another delivery to a ledger. The cost of each earlier line is already recorded, so only the new line needs calculating. The cache likewise keeps intermediate results that the next step will use.

**In practice.** With full attention, KV-cache memory grows with the number of cached positions, layers and K/V heads, the vector dimension, and the number of bytes per element. GPU inference often keeps the cache in GPU memory. CPU inference uses system RAM.

**Optimizing attention and the KV cache**

### FlashAttention and PagedAttention {#10a-flash-paged-attention}

These optimizations address different costs of processing long sequences.

- **FlashAttention** computes exact attention in blocks, reducing traffic to and from GPU memory. Its speedup depends on sequence length, hardware, and implementation. [Dao et al., FlashAttention](https://arxiv.org/abs/2205.14135)
- **PagedAttention** stores the KV cache in blocks allocated as a sequence grows. This reduces wasted memory when serving requests of different lengths and allows shared blocks to be reused. [Kwon et al., PagedAttention](https://arxiv.org/abs/2309.06180)

!!! analogy "Everyday analogy"
    A cook can make fewer trips to the pantry by bringing ingredients to the counter and working in batches. That is the idea behind FlashAttention. PagedAttention is closer to a stockroom manager assigning shelves as an order grows and reusing freed shelves instead of reserving an entire rack for every order.

**In practice.** The model and runtime settings determine the supported length. To measure a benefit, record memory use, time to first token, and throughput at the request lengths and concurrency you expect.

---

## 11. Context Window {#11-context-window}

The **context window** is the maximum sequence length, measured in tokens, available to the model at once. The prompt and generated response both take up space.

!!! analogy "Everyday analogy"
    Your desk has room for only so many documents. Once it is full, making room for a new one means moving something off the desk. The size of the desk corresponds to the context window.

These are the published window sizes for specific releases, as checked on December 10, 2026. Some of these models have since been retired from their public APIs.

| Model release | Advertised context window (tokens) |
| --- | --- |
| GPT-4 Turbo | 128 000 |
| Meta Llama 3 8B | 8K |
| Llama 3.1 8B Instruct | 128K |
| Llama 4 Scout | 10M |
| Llama 4 Maverick | 1M |

Window sizes can differ even within one model family. For local inference, server configuration and available memory also limit the usable length. [GPT-4 Turbo model card](https://developers.openai.com/api/docs/models/gpt-4-turbo), [Llama 3](https://huggingface.co/meta-llama/Meta-Llama-3-8B), [Llama 3.1](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct), [Scout and Maverick comparison](https://huggingface.co/meta-llama/Llama-4-Scout-17B-16E-Instruct)

**What happens when the input is too long?** The interface decides. For example, in the OpenAI Responses API, `truncation=disabled` returns a 400 error for oversized input. With `auto`, the service can drop earlier conversation items. Count the input including the template and leave room for the answer. [The truncation parameter](https://developers.openai.com/api/reference/python/resources/responses/methods/create)

---

## 12. Perplexity {#12-perplexity}

Perplexity measures how surprising a text is to a model. Lower perplexity means the model assigned higher probabilities to the tokens that actually occurred. Higher perplexity means the sequence was less predictable.

!!! analogy "Everyday analogy"
    Try completing “I went to the …”. “Store” might be easy to anticipate. “Quantum superposition” would be surprising. Perplexity summarizes that kind of surprise over a whole text.

**Connection to [Mirostat](#72-mirostat).** If the mean token surprise is H bits, perplexity is 2 raised to the power H. A low value tells you how well the model predicted this text. Factual accuracy requires its own evaluation.

---
