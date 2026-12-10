# Part 2. Decoding parameters in `llama.cpp` {#llamacpp}

For a first reading, follow one generation step: [how a token is chosen](#3-greedy-vs-sampling), [how temperature and filters change the choice](#21-temperature), [where repetition comes from](#51-repeat-penalty), and [why generation stops](#6). The [JSON example](#11-temperature00-top_k1-grammar) shows how a valid prefix can end before the object is closed. To compare settings, use the [short A/B procedure](#133-ab).

The reference defaults were checked against revision `7de1119`. The [prompt-order experiment](#2) records the actual server revision used, `8642541`. For your own binary, compare its `--help` output with your server’s active settings.
