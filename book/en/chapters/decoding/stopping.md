# 6. Length limits and stopping {#6}

| Parameter | Type | Purpose |
| --- | --- | --- |
| `n_predict` | int | Maximum number of tokens to generate |
| `max_tokens` | int | Equivalent limit (OpenAI-compatible alias) |
| `stop` | string array | Stop sequences that end generation |
| `n_keep` | int | Tokens from the start of the prompt retained when the context shifts |

!!! analogy "Everyday analogy"
    Imagine a display board with room for 500 cards. Each card holds a token, sometimes only part of a word. When space runs out, an announcement can end mid-sentence. A stop sequence lets it finish earlier, like an agreed end-of-announcement signal.

### Stop sequences {#-_1}

Stop sequences are checked **after** each token is generated. The server looks for the stop string in the generated text. A match can span token boundaries. Once found, generation stops. The stop string is **excluded** from the returned output.

!!! analogy "Everyday analogy"
    Imagine agreeing to stop a recording when someone says “that’s all.” The phrase signals when to stop and is left out of the transcript.

Typical stop sequences include:

- `"\n\nUser:"` for a chat format
- ````"```"```` for a code block

The runtime handles end-of-generation tokens (EOS/EOG). The string literal `"</s>"` in `stop` means “look for these characters in the text.” In native `/completion`, distinguish stop reasons `eos`, `word`, and `limit`. [llama-server response fields](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/tools/server/README.md)

For a first reading, continue to the [example with two valid JSON values](#11-temperature00-top_k1-grammar). For an existing configuration, consult [repetition penalties and Mirostat](#7) and [context size settings](#8).
