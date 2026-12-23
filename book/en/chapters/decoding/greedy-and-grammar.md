# 11. How greedy decoding works with GBNF {#11-temperature00-top_k1-grammar}

A GBNF grammar constrains the form of a response. At each step, the decoder considers only tokens that can extend the existing prefix without violating the grammar. You can trace the diagram on paper. To run the experiment, you’ll need a [sample request and a local server](#104-json-gbnf).

Suppose the grammar allows only `red` and `blue` as values of `code`. A token’s score before conversion to a probability is called a logit. Suppose the token that would start `green` has the highest logit. The grammar rules it out. Greedy decoding selects the token with the highest logit among the allowed candidates.

```text
root ::= "{\"code\":\"" ("red" | "blue") "\"}"
```

Read the `root` rule from left to right. First, you need to type `{"code":"`, then choose `red` or `blue`, and finally add `"}`. The `|` symbol separates the options. The `\"` inside the rule indicates that the closing quote should be included in the output. So, the result would be `{"code":"blue"}`.

While generating a JSON string, the decoder checks each new token against the grammar, taking into account the characters already emitted and how the text is split into tokens. The probability of a whole word can depend on several steps. Neither greedy decoding nor ordinary random sampling explores the entire tree of possible continuations.

```text
output so far: {"code":"
  ├─ g…  score 8 → ruled out by the grammar
  ├─ b…  score 6 → best allowed choice → continue with blue
  └─ r…  score 4 → allowed but scores lower
```

This is a conditional step, where each of the three candidates starts the word with the corresponding letter. For a completed JSON object, it’s still necessary to include the remainder of the value, the quotation marks, and the curly brackets.

In the [final request](#104-json-gbnf), this grammar works with `temperature = 0` and `top_k = 1`. To test this, reduce `n_predict` to 1. The limit may truncate the allowed prefix before closing the object, although every token that is issued is allowed.

In a reference run on the CPU (`llama-server`, commit `8642541`, `Qwen3.5-4B-Q6_K.gguf`), a limit of 32 tokens produced `{"code":"blue"}` with `stop_type = eos`. With a limit of 1 token, the same request produced just two characters, `{"`, with `stop_type = limit`. A single token can contain several characters.

**Quick tour · 5/5** · [Start the core course](#i) · [Return to the reading paths](#-)
