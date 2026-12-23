# How a model generates text {#ii}

## 13. Inference {#13-inference}

**Inference** means running a trained model. During standard text generation, the model performs a forward pass with fixed weights and produces logits for the next token. The decoder selects a token. If generation continues, that token becomes part of the input for the next step.

**Two measures of inference performance**

- **[Latency](#15-latency-ttft-time-to-first-token){.term-link}** - How much time is required for a response to be given.
- **[Throughput](#16-throughput-tokenssec){.term-link}** - How many tokens the model generates per second

---

## 14. Processing the input and generating tokens (prefill and decode) {#14-prefill-decode-phases}

When processing a single request to the language model, there are usually two stages involved [inference](#13-inference){.term-link}.

!!! use-cases "When this helps"
    - Find out why adding documents delays the first response token.
    - Choose what to measure when output starts immediately but a long report takes a minute to finish.

**Prefill.** The server processes the input prompt. For a model using a KV cache, it saves the keys and values. The causal mask lets the model process several positions in parallel while respecting token order. The server can split a long input into chunks.

Where does the first token of the answer come from? At the end of prefill, the model has already computed scores for possible continuations at the final prompt position. The decoder picks the first token. For example, if the prompt ends in “Snow falls”, the first token of the response might be “tonight”.

**Decode.** If the response needs to continue, the model processes the selected token “tonight” using the KV cache and returns scores for the second response token. The cycle repeats one token at a time.

!!! analogy "Everyday analogy"
    On an exam, you read the entire question before writing the answer one word at a time. The model processes the prompt during prefill. During decoding, it extends the answer one token at a time.

The diagram shows [TTFT](#15-latency-ttft-time-to-first-token) from the moment the client sends the request until it receives the first token. This includes time in the queue, data transfer and prompt processing.

```text
request → queue → prefill → first token → decode → token → … → last token
|                 input K/V              more K/V pairs at each step    |
|←              TTFT                 →|
|←                      time to complete response                      →|
```

---

## 15. Time to first token (TTFT) and end-to-end latency {#15-latency-ttft-time-to-first-token}

Suppose an app streams instructions to a customer. The first step appears almost instantly, but the last takes another eight seconds. Two measurements capture that experience.

!!! distinction "Commonly confused terms"
    - **Time to first token (TTFT)** runs from sending the request to receiving the first response token. If it arrives after 0.4 seconds, TTFT is 0.4 seconds.
    - **Latency** here runs from the same starting point to receiving the full answer. Another 8 seconds after the first token gives `0.4 + 8 = 8.4` seconds total.

**For prompt engineers.** Measure time to first token (TTFT) separately for short and long prompts. For each, compare a request with an empty cache to a repeat request that can reuse the processed prefix. Even a short prompt can take a long time to reach the first token if the queue is long.

---

## 16. Language model server throughput {#16-throughput-tokenssec}

Throughput measures how much work a server does per unit of time. For text generation, a common unit is output tokens per second.

!!! analogy "Everyday analogy"
    Suppose there are four checkout stations in the store. Each station handles one customer per minute. Four customers per minute is the overall result of the store’s operation. Of course, individual purchases still take one minute each.

Report concurrency and count input and output tokens separately. To measure a single response’s speed, count just its tokens over the same interval.

!!! misconception "Common misconception"
    “If the server generates 100 tokens per second, each user receives 100 tokens per second.”

    Suppose four clients each receive 25 tokens in one second. Server throughput is `4 × 25 = 100` output tokens/s. Each client receives 25 tokens/s.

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

!!! distinction "Commonly confused terms"
    - A **server batch** groups requests processed together in one model step. Membership may change at each step.
    - An **asynchronous Batch API** lets you submit, say, 10,000 product listings for classification and retrieve the results later. The server decides how many to process at once.

---

## 18. Speculative decoding with a draft model {#18-speculative-decoding}

In speculative decoding, a small draft model proposes several tokens and the main model checks the entire proposal in one pass.

!!! use-cases "When this helps"
    - Test whether a smaller second model speeds up long answers.
    - Find out why the same optimization helps code completion far more than chat.

In speculative decoding, the verification and correction algorithm preserves the target model’s probability distribution. The speedup depends on how quickly the draft model proposes tokens and how many the target model accepts. If the target model rejects too many proposals, there may be no speedup at all. [Leviathan et al., Speculative Decoding](https://arxiv.org/abs/2211.17192)

!!! analogy "Everyday analogy"
    Imagine that your assistant quickly drafts the letter. You, as an expert, scan the draft and approve entire paragraphs at once, instead of dictating each word individually. If the assistant makes any mistakes, you correct them right away.

**Measuring speedup.** Run the same prompts with and without the draft model. Keep the main model, hardware, sampling settings and concurrency fixed. Repeat after warm-up. Divide output tokens by generation time in each mode. Include drafting and verification time and exclude input processing.

Suppose 240 tokens take 12 seconds without drafting and 8 with it. Speed rises from 20 to 30 tokens/s, a factor of `30 / 20 = 1.5`. If the main model accepts 180 of the 300 proposed tokens, the token acceptance rate is `180 / 300 = 60%`. Output also includes tokens chosen by the main model itself. Compare both metrics separately for code completion and chat. A high acceptance rate alone does not establish a speedup.

---

## 19. Exploring multiple continuations with beam search {#19-beam-search}

In a greedy selection method, there is only one remaining option. Beam search maintains **several candidate solutions** at each step, with the best of these solutions being retained. These candidates are referred to as “beams”. In the end, it selects the best solution from those that have been retained. [Other methods for selecting tokens](#sampling){.term-link}

!!! analogy "Everyday analogy"
    When solving a chess problem, one can make one move and then proceed to only consider that single move. Alternatively, after each move, three potential solutions can be kept aside, and their further developments can be explored. In the second case, the list of possible solutions is updated at every step. This is how beam search with a beam width of three works.

Keeping and comparing several prefixes costs memory and compute. Measure how often those alternatives improve the answer.

!!! use-cases "When this helps"
    - Test whether retaining alternatives reduces dropped negations in short instruction translations.
    - Choose a beam width for speech recognition when the end of a phrase disambiguates similar sounds.

For example, translate the same instructions with greedy decoding and with a beam width of 4. Mark in advance where negation changes the action. Compare missing negations, latency and peak memory.

---

## 20. Token probability and log-probability (logprob) {#20-token-probability-log-probability}

At each step, the model outputs [logits](#logits). To select the token with the highest score among the permissible values, it is sufficient to compare the scores. For random sampling, the decoder receives a distribution of scores for the remaining candidates.

**Token probability** is the conditional probability of a particular token given the prompt and the response generated so far. Together they form the prefix. Check when the probability was measured. For instance, applying a top-K filter changes the distribution. In the [experiment on moving a rule within the prompt](#_13), we recorded the scores before filtering.

A **logprob** is the logarithm of a token’s conditional probability in a given context. With natural logarithms, `p = 10⁻⁶` gives `ln(p) ≈ −13.82`, and `10⁻⁷` gives roughly `−16.12`. With base 10, the corresponding values are −6 and −7. Check the base before comparing scores. Multiplying probabilities across successive steps is equivalent to adding their logarithms in log space.

!!! analogy "Everyday analogy"
    The two maps show the same route in miles and kilometers. The numbers are different, but the order of the distances is preserved. The same applies to the bases of the logarithm. Within the same scale, the more likely token corresponds to a larger value.

For a fixed pair of tokens `A` and `B`, the probability of starting the answer with this pair is `P(A | input) × P(B | input, A)`. To require EOS immediately after `B`, multiply by `P(EOS | input, A, B)`. The server stopping at a length limit is a different event.

!!! misconception "Common misconception"
    “If the token ‘delivered’ has probability 0.98, there’s a 98% chance the order was delivered.”

    The probability of 0.98 applies to the model choosing that token for this prompt. Check the carrier’s record to verify delivery of a particular order.

---
