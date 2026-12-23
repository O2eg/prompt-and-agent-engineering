# 6. Limiting response length and stopping generation {#6}

Generation can end when the model selects an end token, the server detects a stop string or the new-token budget runs out. The stop reason determines what to check first.

!!! use-cases "When this helps"
    - Diagnose why JSON generation stopped midway through a string.
    - Keep the model’s attempt at writing the user’s next turn out of the displayed answer.

| Parameter | Type | Purpose |
| --- | --- | --- |
| `n_predict` | int | Maximum number of tokens to generate |
| `max_tokens` | int | Same limit (OpenAI-compatible alias) |
| `stop` | string\[\] | Stop sequences (generation stops) |
| `n_keep` | int | The number of tokens from the beginning of the prompt that are retained when cutting the context. |

### How stop sequences end generation {#-_1}

The server checks for stop sequences **after** it generates each token. A match can span several tokens. Once the server finds a matching string, generation stops. The final output **excludes the stop sequence**.

**How to select the stop line.** For example, `"\n\nUser:"` is suitable if it indicates the beginning of the next repetition and does not appear in the content of the response. Three backticks can be used to end the generation process as soon as the code block is opened. If you want to use a separate marker to indicate the end of the block, select it separately and test it with the example code.

!!! distinction "Commonly confused terms"
    - The runtime recognizes a special **end token (EOS/EOG)** by its token ID.
    - The server looks for a **stop string** in text. For example, `"</s>"` in `stop` matches those four characters, which can span several tokens.

**How can we find out why the server stopped generating a response?** In the response from the native `/completion` endpoint, look for the field called `stop_type`.

- `eos` means the model selected the end-of-sequence token.
- `word` - The server has found the specified stop string. This can even be several punctuation marks.
- `limit` - The available tokens for generation have been exhausted. Compare the number of tokens issued with `n_predict`, and check how much space is left in the context.

If you are waiting for JSON, check whether you can fully parse the object for any reason. [Response fields of llama-server](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/tools/server/README.md)

For the core course, go to [Context size in §8](#8). Then, move on to the experience with four tokens in §9.1. If you’re currently working with broken JSON, open [the example with two allowed values in §11](#11-temperature00-top_k1-grammar) right away. Specialized parameters, including [DRY penalties and Mirostat](#7), are covered in §7.
