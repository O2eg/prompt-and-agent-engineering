# 11. How greedy decoding works with GBNF {#11-temperature00-top_k1-grammar}

Suppose the grammar allows `code` to be `red` or `blue`. If the model prefers `green`, the grammar rules that continuation out. Greedy picks the highest-scoring valid token at the current step. This also works for a field with only one allowed value.

```text
root ::= "{\"code\":\"" ("red" | "blue") "\"}"
```

Inside a string, each new token is checked against the characters already emitted, taking tokenization into account. A whole word’s probability may depend on several steps. Neither greedy nor ordinary random sampling examines the whole tree of future answers.

```text
already generated: {"code":"
  ├─ g…  score 8 → grammar excludes it
  ├─ b…  score 6 → best valid candidate → continue toward blue
  └─ r…  score 4 → valid but lower-scoring
```

This is an illustrative step in which each candidate starts a word with the indicated letter. Completing the JSON still requires the rest of the value, a closing quote, and a brace.

In the [complete request](#104-json-gbnf), the grammar works with `temperature = 0` and `top_k = 1`. Try reducing `n_predict` to 1. A token limit can cut off a valid prefix before the object closes, even though every emitted token was allowed.

In the recorded CPU run (`llama-server`, commit `8642541`, `Qwen3.5-4B-Q6_K.gguf`), a limit of 32 produced `{"code":"blue"}` with `stop_type = eos`. At a limit of 1, the same request produced the two characters `{"` with `stop_type = limit`. One token can contain several characters.

---
