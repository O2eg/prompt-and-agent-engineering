# 3. Greedy decoding and random sampling in llama.cpp {#3-greedy-vs-sampling}

## Enabling greedy decoding {#greedy}

In the standard llama.cpp sampler chain, set `temperature = 0` for greedy decoding. The decoder chooses the highest-scoring token **among the candidates that reach the temperature step**.

!!! distinction "Commonly confused terms"
    - **`top_k = 1`** leaves a single candidate at the Top-K stage.
    - **`temperature = 0`** selects the leader at the temperature stage. If typical sampling or XTC runs between Top-K and temperature, it may remove the original leader while several candidates remain. See §9.1.

In the usual chain, with other settings at their defaults and a unique leader, both choices yield the same result.

!!! analogy "Everyday analogy"
    The navigator at each intersection chooses the shortest next path. This sequence of decisions can lead to a long detour. Thus, the best token at the current step does not guarantee a successful outcome overall.

### When greedy decoding helps {#_6}

- The greedy selection can be used as a basic mode for comparing two prompts.
- If the scores are fixed, then all stages up to the greedy selection are determined by certain rules, and there is only one leader. The result does not depend on the `seed` - the initial value of the random number generator.

### Limitations of greedy decoding {#_7}

- Greedy decoding can repeat an awkward phrase or select an incorrect label.
- If greedy decoding gives different answers to the same request, find the first position where the tokens differ. Compare the runtime versions and the token scores at that position. Were two candidates tied for the highest score?
- In [GBNF](#4-grammar-gbnf), the choice is limited by the grammar rules. For example, if the grammar allows two labels, check the original data to see whether the model has chosen the correct label.

### How the seed affects reproducibility {#seed}

| Parameter | Type | Default value |
| --- | --- | --- |
| `seed` | int | -1 (random) |

The `seed` initializes the pseudorandom number generator used for sampling. To reproduce a run, also record the model, chat template, llama.cpp build, device type and batching parameters. Pure argmax makes no random draw.

!!! analogy "Everyday analogy"
    In the card program, there’s a number associated with each distribution. If we start with the same deck and shuffle it using the same algorithm, with the number 42 as part of the shuffling process, then the distribution can be repeated. In another program, the number 42 doesn’t tell us anything about the order of the cards. The seed value also makes sense when combined with the conditions for running the program.

**Testing reproducibility with a fixed `seed`.** Prepare `A-YES.json` and start the [photo experiment server](#prompt-order-reproduction) on the CPU, adding `--ubatch-size 64` to the command. This limits the number of tokens in a physical microbatch. Run only one request at a time. Save the code as `seed_probe.py` next to `A-YES.json`. The script removes the JSON schema constraint to allow free generation and sends the same request twice.

```python
import json
from pathlib import Path
from urllib.request import Request, urlopen

body = json.loads(Path("A-YES.json").read_text(encoding="utf-8"))
del body["json_schema"]
body.update(seed=42, temperature=0.8, top_k=40, n_predict=16,
            cache_prompt=False, n_probs=10, post_sampling_probs=False)
for run in (1, 2):
    request = Request("http://127.0.0.1:8080/completion",
                      data=json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=120) as response:
        result = json.load(response)
    steps = result["completion_probabilities"]
    print(run, result["stop_type"], [step["id"] for step in steps])
    for step in steps:
        print(step["id"], [(t["id"], round(t["logprob"], 3))
                           for t in step["top_logprobs"]])
```

In the script directory, run `python3 seed_probe.py > run64.txt`. Stop the server, change only `--ubatch-size 64` to `--ubatch-size 128` and restart it. Run `python3 seed_probe.py > run128.txt`. Compare the token ID lists for both runs within each file, then compare the first runs across files.

!!! misconception "Common misconception"
    “With the same `seed`, different servers always return identical text.”

    Even with the same `seed`, microbatch size, the `llama.cpp` build and hardware can affect token scores. Matching ID lists show repeatability only under the conditions tested. If IDs differ, compare candidates and their [log probabilities](#7_1) at the first differing position. If one list is a prefix of the other, compare lengths and stop reasons (`stop_type`).

---
