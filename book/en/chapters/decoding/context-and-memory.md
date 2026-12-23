# 8. Context length and memory use {#8}

## 8.1 Setting the context window in llama.cpp {#81}

| Parameter | Type | Purpose |
| --- | --- | --- |
| `n_ctx` | int | Context window in tokens |

In llama.cpp, `--ctx-size` sets the context window in tokens. With a value of 0, the common CLI uses the model’s configured size. On a server, check the actual allocation per sequence as well. If a sequence outgrows its window, the server may reject the request, stop generation or shift the window by dropping earlier context. Leave room for new tokens.

!!! use-cases "When this helps"
    - Size a context window for a report, questions and room for answers.
    - Check how much context each request can use during concurrent chats.

**Checking the per-request limit.** Each `llama-server` slot serves one active sequence. Find the startup log entry with the slot count `n_slots`, per-slot limit `n_ctx_slot` and shared cache setting `kv_unified`. Values depend on the build and startup options.

To compare `n_ctx_slot` values, we ran a CPU test using `llama-server` at commit `8642541` with `Qwen3.5-4B-Q6_K.gguf` and `--ctx-size 8192 --parallel 2`. We changed only the cache mode. Both runs reported `n_slots = 2`.

| Cache mode | `n_ctx_slot` with `--ctx-size 8192 --parallel 2` | Planning requests |
| --- | ---: | --- |
| `--no-kv-unified` | 4096 | Each slot has a fixed share. A formatted input of 3500 tokens leaves `4096 − 3500 = 596` positions for output. |
| `--kv-unified` | 8192 | Slots share one cache. One request may use over half the window. Two independent requests of 8192 positions each cannot fit simultaneously. |

Suppose a report and question use 3500 tokens including the template’s special tokens. Reserving 800 tokens for output brings the total to `3500 + 800 = 4300`. With `--no-kv-unified` and `n_ctx_slot = 4096`, trim at least `4300 − 4096 = 204` input tokens or change the settings. With `--kv-unified`, check how much of the shared cache the other request will use.

## 8.2 Extending the context window with RoPE scaling {#82-rope-scaling}

| Parameter | Type | Purpose |
| --- | --- | --- |
| `rope_freq_base` | float | Base [RoPE](#7-positional-encoding) frequency{.term-link} |
| `rope_freq_scale` | float | Frequency scaling factor |

RoPE scaling changes the way tokens are encoded. In some models, a specific scaling method has already been used during training. In other models, it is applied during runtime to handle sequences that are longer than those used during training. Increasing the available window size does not necessarily improve the quality of results. Check whether the specific facts are extracted from the beginning, middle, and end of the long input.

!!! analogy "Everyday analogy"
    By reducing the scale of the map, you can fit the entire route on a single page. Check that the necessary turns are still visible. The capacity and visibility of various elements are measured separately.

---
