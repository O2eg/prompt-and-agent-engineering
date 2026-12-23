# Part 1. How a language model works {#i}

## 1. Inside a Transformer language model {#1-transformer}

An autoregressive language model builds a response one fragment at a time. We call these fragments [tokens](#2-token-subword). Each token has a position in the sequence. Suppose each word in “Snow falls tonight” takes one token. At the first position, the model sees “Snow” and scores possible continuations. At the second position, it sees “Snow falls” and predicts the third token.

During training, the entire example is available in advance. How can we keep the model from seeing “tonight” at the second position?

In an autoregressive Transformer, a **causal mask** prevents each position from attending to later tokens. Each position can attend to itself and every position to its left. Even when the server processes several positions in parallel, the second position receives no information from the third. Other architectures, such as Mamba, use state space models. [Transformer](https://arxiv.org/abs/1706.03762) and [Mamba](https://arxiv.org/abs/2312.00752)

!!! analogy "Everyday analogy"
    Imagine reading a mystery novel. In chapter five, a witness tells you when their train left. You can turn back to the timetable in chapter two to check the story, but you can’t peek at chapter six. In a Transformer, attention lets the model draw on earlier positions, while the causal mask blocks access to future tokens.

What happens inside one block of a decoder that generates text? At the input, each token is represented by a vector, a list of numbers. This initial representation is called an [embedding](#6-embedding).

1. [Causal self-attention](#8-attention-self-attention) gathers information for each position from that position and the preceding ones.
2. The same feed-forward network (FFN) transforms the result at each position independently.

Both sublayers of the decoder block, attention and the feed-forward network, have a **residual connection**. The input vector follows two paths. The sublayer transforms it on one path. On the other it passes through unchanged. At the `+` sign we add the two vectors coordinate by coordinate. For an input of `(2, 1)` and a sublayer output of `(0, 3)`, the sum is `(2, 4)`. The number of coordinates stays the same.

Trace both paths in the diagram, first for attention and then for the FFN. This version of the block applies normalization before each sublayer to control the scale of the numbers.

```{.text .ascii-diagram role="img" aria-label="The block input reaches the first addition both directly and through normalization and attention. The result reaches the next addition directly and through normalization and the feed-forward network."}
Input
  +----------------------+
  v                      |
Normalization            |
  v                      |
Causal self-attention    |
  v                      |
 (+) <-------------------+
  +----------------------+
  v                      |
Normalization            |
  v                      |
 FFN                     |
  v                      |
 (+) <-------------------+
  v
Block output
```

---

## 2. Tokens and subwords {#2-token-subword}

The basic units a language model processes are **tokens**. A token can represent a word, part of a word, punctuation or a single character.

A tokenizer might split “unpredictability” into `un` + `pre` + `dict` + `abil` + `ity` and “unhappiness” into `un` + `h` + `appiness`. The exact split depends on the tokenizer. Token boundaries can cut across word roots and affixes. A common word such as “the” or “and” may fit in one token, sometimes with the space that precedes it.

Each token in the vocabulary has a numerical ID. Each occurrence of a token takes one position in the [context window](#11-context-window). The [cost of a request](#56-token-economics) often depends on the token count.

---

## 3. Tokenizers and tokenization {#3-tokenizer-tokenization}

A **tokenizer** converts text into a sequence of token IDs. Several models can share a tokenizer. A different vocabulary or set of rules can give a different split for the same text.

!!! use-cases "When this helps"
    - Estimate the cost of processing 1,000 reviews in several languages.
    - Find out why a request no longer fits the context window after a model switch.
    - Check whether each class label is a single token before comparing label probabilities.

To compare two tokenizers, give them exactly the same string, including spaces and punctuation. Check where each token starts and ends in the original string. Even when the boundaries match, the two vocabularies may assign different IDs to the same text. To measure a prompt’s length, use the tokenizer for the model that will receive it.

To estimate the cost of processing 1,000 reviews, sample 100 typical reviews per language. Average the token counts for requests including instructions and for responses separately. Multiply both averages by the expected review count for that language and apply the respective input and output rates (§56). When comparing labels, tokenize each where it would appear in the response, including any leading space.

!!! analogy "Everyday analogy"
    Suppose two printers use stamps to print the word “steamboat”. One has stamps for “steam” and “boat”, the other for “ste” and “amboat”. The word looks the same on paper, but the lists of stamps differ. A tokenizer splits a string according to its vocabulary and rules. It can even split a word in the middle of a root.

---

## 4. How byte pair encoding (BPE) merges word fragments {#4-bpe-byte-pair-encoding}

Byte pair encoding (BPE) is a common tokenization algorithm. When building the vocabulary, it repeatedly merges frequent pairs of adjacent units. The initial units can be characters or bytes. To tokenize a new string, the tokenizer applies the learned merge rules in priority order.

!!! analogy "Everyday analogy"
    The stenographer replaces the frequently occurring pair of “t” and “h” with a single symbol. Later on, this symbol is combined with “e”. When new text comes in, the stenographer applies the already learned abbreviations in the established order.

**In practice.** A sequence that occurred frequently when the vocabulary was built may fit in a single token. To compare token counts for Russian prose and Python code, run examples of both through the same tokenizer. [Using BPE to handle rare words](https://aclanthology.org/P16-1162/)

---

## 5. Special tokens (BOS, EOS, and PAD) {#5-bos-eos-pad-tokens}

Special tokens

- **BOS** - Markers indicate the beginning of a sequence of text. This is a signal from the model: “This is where the input begins.”
- **EOS** (End of Sequence) indicates the end of a sequence. The generation environment can end the response based on a separate marker indicating the end of a replica.
- **PAD** (Padding) - A “padding” mechanism used to equalize the lengths of sequences during packet processing.

The set of special tokens depends on the tokenizer and the dialog template. Even without EOS, the generation process may end due to a limit on the number of new tokens or when a certain condition is met.

!!! use-cases "When this helps"
    - Check whether the chat template and tokenizer both added a start token.
    - Diagnose why the model continues the conversation as the user after answering.
    - Batch examples of different lengths for fine-tuning.

---

## 6. Token embeddings {#6-embedding}

An embedding represents an object as a vector of numbers. For text, specify what the vector represents.

!!! distinction "Commonly confused terms"
    - An **input token embedding** is a learned vector. The model looks it up by token ID. Subsequent layers transform it using information from surrounding positions.
    - A **retrieval embedding** represents a whole query or document passage. A [retrieval model](#41a-embedding-models) produces it. How well vector proximity captures the intended meaning depends on training and the similarity metric.

For example, [cosine similarity](#41a-embedding-models) is used to compare the directions of two non-zero vectors. A value close to 1 indicates that the directions of the vectors are almost the same. Two fragments with such vectors may still differ in important details, such as the order of the items in the order.

!!! analogy "Everyday analogy"
    Imagine a grocery store where each product has a card listing its properties. To compare two baskets of groceries, you need a description of each basket as a whole. Product cards alone won’t tell you which baskets serve a similar purpose.

---

## 7. Positional encoding {#7-positional-encoding}

The order of tokens changes the meaning. The classical Transformer adds position vectors to the input embeddings. In other architectures, the position can be taken into account directly during the attention calculation.

**In depth.** The [next section](#8-attention-self-attention) introduces two vectors. A query Q describes what the current position is looking for, and a key K provides something to compare it with. Rotary positional encoding (RoPE) rotates these vectors according to position. Scaling settings for long texts depend on the model. [RoFormer](https://arxiv.org/abs/2104.09864)

---

## 8. Attention and self-attention {#8-attention-self-attention}

**Attention** assigns weights to the positions a token can attend to. A larger weight gives the data at that position a greater contribution to the weighted sum.

For example, in “Anna went to the store. She bought milk”, the representation of “She” can incorporate information from the earlier name “Anna”.

**How two vectors become one.** An attention layer can do several calculations in parallel. Each of these units is called an **attention head**. Let’s follow one head. It applies three learned transformations to the input vector at each position to obtain three vectors.

- The **query Q** describes what information the current position needs.
- The **key K** is compared with the query. The result helps determine the weight of the position.
- The **value V** carries information from the position. The model multiplies it by that position’s attention weight before adding the contributions together.

Let’s compute the output of one attention head at the second position in a two-token sequence. We need only the second query Q₂. The causal mask lets this position attend to both positions, so we need both keys K₁ and K₂ and both values V₁ and V₂. We would need Q₁ to compute the output at the first position.

!!! analogy "Everyday analogy"
    Imagine mixing a song from two tracks. Your **Q** is “I want to hear the vocals more clearly.” Using the track labels **K**, you decide how much weight to give each track, say ¾ to the vocals and ¼ to the guitar. Then you mix the actual audio signals **V** using those weights.

Compare Q₂ with each key. First divide the query by the square root of the number of coordinates in a key. Each key has two coordinates, so the divisor is √2. Suppose `Q₂ / √2 = (ln 3, 0)`. The number ln 3 makes the arithmetic easy because `exp(ln 3) = 3`.

The score for each position is a dot product. Multiply corresponding coordinates of the scaled query and the key, then add the products.

| № | Key K | Value V | Score | Weight |
| --- | --- | --- | --- | --- |
| 1 | (1, 0) | (4, 0) | ln 3 × 1 + 0 × 0 = ln 3 | 3/4 |
| 2 | (0, 1) | (0, 8) | ln 3 × 0 + 0 × 1 = 0 | 1/4 |

How do the similarity scores become attention weights of ¾ and ¼? [Softmax](#softmax) takes the exponentials of the scores, here 3 and 1, and divides each by their sum, 4. In the diagram, `sqrt(2)` means √2 and `x` means multiplication of a vector V by its weight. Add the results coordinate by coordinate.

```{.text .ascii-diagram role="img" aria-label="Comparing the scaled query Q₂ with K₁ and K₂ gives ln 3 and 0. Softmax yields weights of ¾ and ¼. Multiplying V₁ and V₂ by their weights and adding gives (3, 2)."}
                 Q2 / sqrt(2)
                  /        \
           dot with K1    dot with K2
                  |          |
                ln 3         0
                  |          |
                  v          v
               [    softmax     ]
                  |          |
                 3/4        1/4
                  |          |
V1 = (4, 0) ----> x          x <---- V2 = (0, 8)
                  |          |
                (3, 0)    (0, 2)
                  |          |
                  +--> (+) <-+
                        |
                        v
                      (3, 2)
```

`¾ × (4, 0) + ¼ × (0, 8) = (3, 0) + (0, 2) = (3, 2)`

The resulting vector `(3, 2)` is the output of one head at the second position. The model passes it on for further processing.

!!! misconception "Common misconception"
    “An attention weight of ¾ means the model has a 75% chance of repeating the first token.”

    An attention head combining two value vectors with weights ¾ and ¼ computes `¾ × V₁ + ¼ × V₂`. The same vectors may get different weights at the [next step](#10-kv-cache). Continuation probabilities come from a separate softmax over vocabulary scores.

---

## 9. Multi-head attention {#9-multi-head-attention}

In a typical multi-headed attention mechanism, each head has its own process for transforming the input vector into Q, K, and V formats. The heads calculate their attention scores concurrently, and a layer combines their outputs. Sometimes, a pattern can be detected in the attention scores of certain heads, such as attention to the previous word. This head doesn’t have the pre-defined task of “verifying grammar”.

!!! analogy "Everyday analogy"
    Several photos taken from different angles of the same table help to reveal details that are obscured in one of the photos. The details that can be seen depend on the angle from which the photo is taken.

**Connection to the [KV cache](#10-kv-cache).** In standard multi-head attention each query head has its own K and V heads. In grouped-query attention (GQA), several query heads share a pair of K/V heads. In multi-query attention (MQA), there is one such pair per layer. [Ainslie et al., GQA](https://arxiv.org/abs/2305.13245)

---

## 10. The KV cache {#10-kv-cache}

For positions the model has already processed, the attention layer stores keys K and values V in a **KV cache**. When the model adds a third token, it can reuse the keys and values for the first two positions.

!!! use-cases "When this helps"
    - Budget GPU memory for context after loading the weights.
    - Explain why memory use grows as a conversation gets longer.
    - Estimate how many long requests the server can handle concurrently.
    - Identify computations you can skip when generating the next token.

To process the next token, the attention head compares its query Q with the cached keys K and the new token’s own key. If you edit the first token in the input, the representation of the second can also change. You can no longer assume that the cached K and V for the entire phrase are valid. How much the cache stores and at what precision depends on the implementation.

Processing the initial input is called *prefill*. Once the decoder has selected the first response token, each *decode* step processes the newly added token to obtain scores for the next one. [Timeline of the two phases](#14-prefill-decode-phases)

**Add a third token** to the [two-token example](#8-attention-self-attention). Retrieve the first two K and V pairs from the cache. For the new position, compute `Q₃ / √2 = (0, ln 2)`, `K₃ = (0, 0)` and `V₃ = (4, 4)`. Store the third pair of K and V in the cache.

Compare the third query Q₃ with all three keys K₁, K₂ and K₃. The scores are `0, ln 2, 0` and their exponentials are `1, 2, 1`. Dividing by their sum, 4, gives weights of `¼, ½, ¼`.

```{.text .ascii-diagram role="img" aria-label="Step three reuses two cached key-value pairs and adds a third. The query Q₃ produces new attention weights for all three positions."}
Position         1           2           3

Q2 weights      3/4         1/4
Step 2 cache  [K1, V1]    [K2, V2]
                 |           |       new pair
                 v           v           v
Step 3 cache  [K1, V1]    [K2, V2]    [K3, V3]
Q3 weights      1/4         1/2         1/4
```

`¼ × (4, 0) + ½ × (0, 8) + ¼ × (4, 4) = (2, 5)`

The first position’s weight changed from ¾ to ¼ even though its key and value stayed the same. The cache saved us the work of recomputing two K/V pairs. We still had to compare the new query with their keys. [How the KV cache works](https://huggingface.co/docs/transformers/cache_explanation)

!!! analogy "Everyday analogy"
    Back in the recording studio, suppose you add drums to the vocal and guitar tracks. You now want the guitar to stand out. You already have the first two recordings and their labels. You assign the vocals, guitar and drums new weights of ¼, ½ and ¼ respectively. The vocal weight changed from ¾ to ¼ even though the recording stayed the same.

**How much memory does one conversation’s KV cache need?** Suppose all 32 layers use full attention with 8 K/V heads each. At each position, each K/V head stores a key K and a value V, two vectors of 128 numbers each. Each FP16 number takes 2 bytes. For grouped-query attention (GQA), count the K/V heads even if there are more query heads.

1. Across all layers one token needs `32 × 8 × 2 × 128 × 2 = 131,072` bytes, or 128 KiB.
2. For 8192 positions including input and response tokens already processed, that’s `8192 × 128 KiB = 1 GiB`. Each GiB holds 1024 MiB, each MiB 1024 KiB and each KiB 1024 bytes.
3. Four independent conversations of that length with no shared cache blocks need 4 GiB. If weights and buffers leave 3 GiB for the cache, the fourth full conversation won’t fit.

This only counts K and V. Servers may reserve the entire window up front or allocate it in chunks. Check cache size in the startup log and peak memory at the expected concurrency. If some layers run on the CPU, check where their K and V reside.

### How FlashAttention and PagedAttention use memory {#10a-flash-paged-attention}

When processing a long request, the server has to read data from the memory of the video card multiple times. It also needs to store the keys and values of the already processed tokens in the KV-cache. For these two tasks, different optimizations are used.

!!! distinction "Commonly confused terms"
    - **FlashAttention** changes how attention is computed. Processing matrices in tiles reduces reads and writes to GPU memory. [Dao et al., FlashAttention](https://arxiv.org/abs/2205.14135)
    - **PagedAttention** changes the KV cache layout. The server allocates blocks as sequences grow and can share blocks across requests. [Kwon et al., PagedAttention](https://arxiv.org/abs/2309.06180)

You can combine both. If four requests share the first 1024 tokens, a server supporting prefix sharing can store their K and V once. In the 32-layer example, eliminating three copies saves `3 × 1024 × 128 KiB = 384 MiB`. FlashAttention alone doesn’t guarantee this saving.

!!! analogy "Everyday analogy"
    The cook brings products from the storage room for several servings at once, and processes them in batches on the table. This makes it easier to handle FlashAttention: working in blocks reduces the number of data transfers. PagedAttention solves a different problem. As the order grows, identical boxes are allocated to the storage room as needed. The last box may remain half-empty, and after the order is delivered, other products will be placed in those boxes.

**For this exercise.** The supported length is determined by the model and the settings used for execution. To assess the benefits of optimization, measure the memory usage, the latency of the first token, and the throughput capacity at your request length and number of concurrent users.

---

## 11. The context window {#11-context-window}

The context window is the maximum number of tokens the model can process at once. Both the prompt and the response generated so far occupy space in that window.

!!! use-cases "When this helps"
    - Decide how many passages fit alongside the question and instructions.
    - Leave room for the entire answer, including every row of a report.
    - Check whether the latest request includes an agreement from early in the conversation.

Suppose a 4096-token window reserves 600 tokens for instructions and the question and 1024 for the answer. That leaves `4096 − 600 − 1024 = 2472` for documents. At 500 tokens per passage including separators, four fit. A fifth would exceed the limit by 28 tokens. Input counts include special tokens.

!!! analogy "Everyday analogy"
    Suppose there are 40 lines on the sheet. The conditions and their descriptions take up 32 lines. If we want to write the solution on the same sheet, then there are only 8 lines left. Each additional line of conditions reduces one line from the solution. This way, we can allocate space in the overall input and output window.

In the table, there are examples from the Ollama catalog, sorted by popularity. Specific tags have been selected; these tags were updated from November 11th to December 11th, 2026. The window size is indicated as it was published for each tag. [Ollama Catalog](https://ollama.com/library?sort=popular)

| Ollama model tag | Advertised context window in tokens |
| --- | --- |
| [`qwen3.8:27b-dflash2-nvfp4`](https://ollama.com/library/qwen3.8/tags) | 256K |
| [`qwen4:35b-a3b`](https://ollama.com/library/qwen4/tags) | 1M |
| [`inkling-2-mini:26b-a5b`](https://ollama.com/library/inkling-2-mini/tags) | 1M |
| [`medgemma2:e4b`](https://ollama.com/library/medgemma2/tags) | 128K |
| [`medgemma2:26b`](https://ollama.com/library/medgemma2/tags) | 256K |
| [`molmo3:4b`](https://ollama.com/library/molmo3/tags) | 16K |

The two MedGemma 2 variants differ by a factor of two in context length. For a local deployment, check how many tokens Ollama has allocated on your machine. Load the model and run `ollama ps`. The `CONTEXT` column shows the window for that instance. A 40,000-token request won’t fit in a 32,768-token window, even if the model card lists 256K. [How Ollama allocates context memory](https://docs.ollama.com/context-length)

**What happens if the request cannot fit into the context window of the model?** The result depends on the settings of the program that processes the request. For example, in the OpenAI Responses API, when `truncation=disabled` is used, an input that’s too long results in a 400 error. When `auto` is used, the service may remove earlier elements of the conversation. Before sending the request, estimate the length of the input, taking into account the template, and leave enough space for the response. [Parameter: truncation](https://developers.openai.com/api/reference/python/resources/responses/methods/create)

---

## 12. Perplexity {#12-perplexity}

Perplexity indicates how well the model can predict the tokens in the text. The lower the perplexity, the better the model’s overall ability to predict these tokens.

!!! use-cases "When this helps"
    - Compare fine-tuning checkpoints on the same held-out text with identical tokenization.
    - Check whether adapting to technical manuals hurt prediction on everyday support requests.

Compute perplexity separately for manuals and customer requests. If fine-tuning lowers it on manuals but raises it on requests, one combined figure can hide the regression.

!!! analogy "Everyday analogy"
    Try guessing the words in a familiar recipe as you reveal them one at a time. After “add salt to” you might expect “taste”. One unusual phrase will surprise you more. Perplexity summarizes how predictable the tokens in the entire text were for the model. A recipe with the quantities mixed up can still sound perfectly predictable.

**Why use a geometric mean?** Suppose each word in “Snow falls tonight” takes one token. Both models see “Snow”. Which model assigns a higher probability to the continuation “falls tonight”?

To calculate perplexity, record the probabilities the model assigns to the actual words in “Snow falls tonight”. Even if the model expects “melts” after “Snow”, record the probability it assigns to “falls”. For the next step, show both models “Snow falls” and record the probability each assigns to “tonight”. This way both models score the same text.

| Quantity | Model `A` | Model `B` |
| --- | --- | --- |
| Probability of “falls” after “Snow” | 0.50 | 0.30 |
| Probability of “tonight” after “Snow falls” | 0.125 | 0.30 |
| Arithmetic mean | 0.3125 | 0.30 |
| Probability of the whole continuation | 0.50 × 0.125 = 0.0625 | 0.30 × 0.30 = 0.09 |

Model `A` has the higher arithmetic mean of the two token probabilities. Yet model `B` assigns a higher probability to the entire continuation “falls tonight” after “Snow”. To get the probability of the continuation, we multiply the conditional probabilities of its tokens.

What single probability could we assign to both tokens to get the same product? For `A` it’s `√0.0625 = 0.25`, and for `B` it’s `√0.09 = 0.30`. This is the **geometric mean**. For n tokens, take the nth root of the product.

Perplexity is the reciprocal of this mean. For `A` we get `1 / 0.25 = 4`. For `B` we get `1 / 0.30 ≈ 3.33`. In the [training example](#pretraining-next-token), we obtain the same value of 4 for `A` from the average loss.

For direct comparison of the complexity of a token, use the same text and the same tokenization method. If the division is done differently, both the number of factors and the degree of the root may change.

**The link to [Mirostat](#72-mirostat).** If the observed tokens have an average surprisal of H bits, perplexity is 2 raised to the power H. Whether the answer is factually correct is a separate question.

---
