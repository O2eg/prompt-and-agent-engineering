# How a model generates text {#ii}

## 13. Inference {#13-inference}

**Inference** means running a trained model. During standard text generation, the model performs a forward pass with fixed weights and produces logits for the next token. The decoder selects a token. If generation continues, that token becomes part of the input for the next step.

**Two measures of inference performance**

- **[Latency](#15-latency-ttft-time-to-first-token){.term-link}** - How much time is required for a response to be given.
- **[Throughput](#16-throughput-tokenssec){.term-link}** - How many tokens the model generates per second

---

## 14. Processing the input and generating tokens (prefill and decode) {#14-prefill-decode-phases}

When processing a single request to the language model, there are usually two stages involved [inference](#13-inference){.term-link}.

**Prefill.** The server processes the input prompt. For a model using a KV cache, it saves the keys and values. The causal mask lets the model process several positions in parallel while respecting token order. The server can split a long input into chunks.

Where does the first token of the answer come from? At the end of prefill, the model has already computed scores for possible continuations at the final prompt position. The decoder picks the first token. For example, if the prompt ends in “Snow falls”, the first token of the response might be “tonight”.

**Decode.** If the response needs to continue, the model processes the selected token “tonight” using the KV cache and returns scores for the second response token. The cycle repeats one token at a time.

!!! analogy "Everyday analogy"
    In the exam, you first read the entire question. Then, you write down your answer, gradually continuing from where you left off. In the model for processing the input question, there’s a function called “prefill”. During the “decode” process, the continuation of the answer is added one token at a time.

In the diagram [TTFT](#15-latency-ttft-time-to-first-token), the time from sending a request to receiving the first token is measured. During this period, there is waiting time in the queue, data transmission, and processing of the input data.

```text
request → queue → prefill → first token → decode → token → … → last token
|                 input K/V              more K/V pairs at each step    |
|←                      time to complete response                      →|
```

---

## 15. Time to first token (TTFT) and end-to-end latency {#15-latency-ttft-time-to-first-token}

- Under **Latency**, we refer to the time from the moment a request is sent until the model receives a complete response.
- **TTFT** (*time to first token*) measures how long the client waits between sending the request and receiving the first token.

**For prompt engineers.** Measure time to first token (TTFT) separately for short and long requests. Compare a cold cache with a repeat request where the server can reuse a previously processed prefix. A long queue can keep a client waiting even for a short prompt.

---

## 16. Language model server throughput {#16-throughput-tokenssec}

Distinguish the rate each client sees from the server’s total throughput. If four clients each receive 25 tokens in a second, the server has delivered 100 tokens in that second. When comparing runs, record the number of concurrent requests and report input and output token counts separately.

!!! analogy "Everyday analogy"
    Suppose there are four checkout stations in the store. Each station handles one customer per minute. Four customers per minute is the overall result of the store’s operation. Of course, individual purchases still take one minute each.

**Connection to [quantization](#24-quantization-gguf-gptq-awq-exl2).** It reduces the amount of storage required for weights. Its impact on processing speed depends on the hardware, format, and available computing cores.

---

## 17. Batch size and continuous batching {#17-batch-size-continuous-batching}

The **batch size** here refers to the number of requests that the server processes together at this step.

In **continuous batching**, the server can accept a new request while still processing the other requests. Suppose there are two places available. Request `A` is completed after the second step. Request `B` takes five steps to complete, and Request `C` is waiting. The dot indicates a free spot.

```{.text .ascii-diagram role="img" aria-label="In a fixed batch C waits until step six, after A and B finish. With continuous batching C takes the place of A at step three while B is still running."}
Step          1 2 3 4 5 6 7 8

Fixed batch
Slot 1        A A . . . C C C
Slot 2        B B B B B . . .

Continuous batching
Slot 1        A A C C C . . .
Slot 2        B B B B B . . .
```

The **Asynchronous Batch API** allows for the sending of, for example, 10,000 cards for classification, with the results being received later. How to distribute the computations within this process is determined by the server.

---

## 18. Speculative decoding with a draft model {#18-speculative-decoding}

Accelerating the generation process by using a smaller “draft model” that quickly generates several candidate tokens. The larger model then checks all of them at once during one pass.

!!! analogy "Everyday analogy"
    Imagine that your assistant quickly drafts the letter. You, as an expert, scan the draft and approve entire paragraphs at once, instead of dictating each word individually. If the assistant makes any mistakes, you correct them right away.

In speculative decoding, the verification and correction algorithm preserves the target model’s probability distribution. The speedup depends on how quickly the draft model proposes tokens and how many the target model accepts. If the target model rejects too many proposals, there may be no speedup at all. [Leviathan et al., Speculative Decoding](https://arxiv.org/abs/2211.17192)

---

## 19. Exploring multiple continuations with beam search {#19-beam-search}

In a greedy selection method, there is only one remaining option. Beam search maintains **several candidate solutions** at each step, with the best of these solutions being retained. These candidates are referred to as “beams”. In the end, it selects the best solution from those that have been retained. [Other methods for selecting tokens](#sampling){.term-link}

!!! analogy "Everyday analogy"
    When solving a chess problem, one can make one move and then proceed to only consider that single move. Alternatively, after each move, three potential solutions can be kept aside, and their further developments can be explored. In the second case, the list of possible solutions is updated at every step. This is how beam search with a beam width of three works.

Storing and comparing multiple prefixes requires additional memory and computational resources. Whether the result is suitable for translation or free dialogue is determined by testing it with examples of the task.

---

## 20. Token probability and log-probability (logprob) {#20-token-probability-log-probability}

At each step, the model outputs [logits](#logits). To select the token with the highest score among the permissible values, it is sufficient to compare the scores. For random sampling, the decoder receives a distribution of scores for the remaining candidates.

**Token probability** is the conditional probability of a particular token given the prompt and the response generated so far. Together they form the prefix. Check when the probability was measured. For instance, applying a top-K filter changes the distribution. In the [experiment on moving a rule within the prompt](#_13), we recorded the scores before filtering.

A **logprob** is the logarithm of a token’s conditional probability in a given context. With natural logarithms, `p = 10⁻⁶` gives `ln(p) ≈ −13.82`, and `10⁻⁷` gives roughly `−16.12`. With base 10, the corresponding values are −6 and −7. Check the base before comparing scores. Multiplying probabilities across successive steps is equivalent to adding their logarithms in log space.

For a fixed pair of tokens `A` and `B`, the probability of starting the answer with this pair is `P(A | input) × P(B | input, A)`. To require EOS immediately after `B`, multiply by `P(EOS | input, A, B)`. The server stopping at a length limit is a different event.

!!! analogy "Everyday analogy"
    The two maps show the same route in miles and kilometers. The numbers are different, but the order of the distances is preserved. The same applies to the bases of the logarithm. Within the same scale, the more likely token corresponds to a larger value.

The high probability of the word “delivered” indicates that it is a continuation of the text. To check whether a specific order has been delivered, one can refer to the delivery service’s records.

---
