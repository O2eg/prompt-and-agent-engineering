# How a model generates text {#ii}

## 13. Inference {#13-inference}

**Inference** means using a trained model to produce an answer. During ordinary inference, the weights stay fixed. Training is the process that changes them.

!!! analogy "Everyday analogy"
    Think of training as the years you spend learning a profession. Inference is applying what you learned to a particular job, using the skills you already acquired.

**Two measures of inference performance**

- **[Latency](#15-latency-ttft-time-to-first-token){.term-link}** measures how long the answer takes.
- **[Throughput](#16-throughput-tokenssec){.term-link}** measures how many tokens are generated per second.

---

## 14. Prefill / Decode Phases {#14-prefill-decode-phases}

[Inference](#13-inference){.term-link} has two phases:

**Prefill.** The server processes the available prompt and, for a model with a KV cache, stores keys and values. With a causal mask, it can compute several positions in parallel. Long inputs can be processed in chunks.

**Decode.** The model generates the answer one token at a time, using the KV cache from preceding steps.

!!! analogy "Everyday analogy"
    During an exam, first you read the question and work out what it asks. Then you write the answer. These correspond roughly to prefill and decode.

**How this affects what the user sees**

- **[TTFT](#15-latency-ttft-time-to-first-token)** is time to first token. Prefill can account for a substantial part of it. From the client’s perspective, TTFT also includes queuing, transfer, request preparation, and delivery of the first token.
- Decode speed determines how quickly the rest of the answer appears.

```text
request → queue → prefill → first token → decode → token → … → last token
|                 input K/V                K/V extended at later steps
|←             TTFT                    →|
|←                        time to complete response                     →|
```

---

## 15. Latency / TTFT (Time to First Token) {#15-latency-ttft-time-to-first-token}

- **Latency** here is the elapsed time between the request and the complete response.
- **TTFT** is the time until the first token arrives.

!!! analogy "Everyday analogy"
    In a restaurant, dishes arrive as they are ready. Time from ordering to the first plate corresponds to TTFT. The order is complete when the waiter brings the final dish.

**In practice.** Measure TTFT for short and long requests, with warm and cold caches. A growing queue can make even a short prompt feel slow.

---

## 16. Throughput (tokens/sec) {#16-throughput-tokenssec}

Distinguish the rate seen by one client from total server throughput. If each of four clients receives 25 tokens in one second, the server produced 100 output tokens per second. Report concurrency and count input and output tokens separately when comparing measurements.

!!! analogy "Everyday analogy"
    A store has four registers. Each serves one customer per minute. The store serves four customers per minute even though an individual transaction still takes a minute.

**Connection to [quantization](#24-quantization-gguf-gptq-awq-exl2).** Quantization reduces weight storage. Its speed effect depends on hardware, format, and the compute kernels available.

---

## 17. Batch Size / Continuous Batching {#17-batch-size-continuous-batching}

**Batch size** here means the number of requests processed together.

**Continuous batching** lets the server admit new requests as slots become available while other requests in the batch are still running.

!!! analogy "Everyday analogy"
    Think of restaurant tables. In fixed batching, the next group waits until the current group has finished. With continuous batching, a new diner can take a table as soon as its previous occupant leaves.

Continuous batching schedules active requests across generation steps. An asynchronous Batch API addresses a different client need: submit 10,000 records for classification and retrieve the answers later. The server chooses its internal scheduling method.

---

## 18. Speculative Decoding {#18-speculative-decoding}

A small **draft model** quickly proposes several candidate tokens. A larger target model verifies the proposed tokens together in one pass.

!!! analogy "Everyday analogy"
    An assistant drafts a letter. You can scan and approve whole passages at once instead of dictating every word. When the draft goes wrong, you correct it at that point.

With an exact acceptance and correction algorithm, the target model’s distribution is preserved. The speedup depends on draft cost and acceptance rate. If the target rejects proposals frequently, there may be no gain. [Leviathan et al., Speculative Decoding](https://arxiv.org/abs/2211.17192)

---

## 19. Beam Search {#19-beam-search}

As an alternative to ordinary [sampling](#sampling){.term-link}, beam search keeps **several partial hypotheses** (beams) at each step and selects a complete sequence from the surviving candidates using its scoring rule.

!!! analogy "Everyday analogy"
    In chess, playing a single move resembles committing to one continuation. Mentally exploring three to five lines several moves ahead is closer to beam search: you keep a shortlist of promising sequences.

Beam search stores multiple continuations and ranks them using the chosen scoring function. This requires extra memory and computation. Test whether the results suit translation or open-ended conversation on examples of the actual task.

---

## 20. Token Probability / Log-Probability {#20-token-probability-log-probability}

At each generation step, the model’s scores define a probability distribution over possible next tokens.

**Token probability** is a number from 0 to 1 assigned to a particular token.

A **logprob** is the logarithm of a token’s conditional probability given its context. With natural logs, `p = 10⁻⁶` gives `ln(p) ≈ −13.82`, and `10⁻⁷` gives about `−16.12`. Using base 10 would give −6 and −7. Check the base before comparing values. Multiplying probabilities over successive steps corresponds to adding their logarithms.

!!! analogy "Everyday analogy"
    Two maps can give the same distances in miles and kilometers. The numbers differ, but their ordering stays the same. Likewise, within one log scale, the more probable token has the larger logprob.

A high probability for the word “delivered” tells you about a text continuation. The delivery service’s record tells you whether a particular order was delivered.

---
