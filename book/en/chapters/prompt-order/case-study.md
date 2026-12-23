# What changed the decision to publish a photo - the block order or the explanation? {#2}

In the original moderation example, Gemma 3n E4B sometimes allowed a photograph of a famous person to be published when given prompt `A` (`can_be_used: true`). The rules of the exercise prohibit publishing such photographs, so the expected value was `false`. Let’s examine how the two prompts differed.

<span id="a"></span>In version `A` the model saw the photo attributes first, followed by an explanation and the publication rule. <span id="b"></span> In `B` the rule came before the data and the explanation was removed. Two things changed between `A` and `B`.

Prompts `A`-`D` vary the order of the photo attributes and the publication rule, as well as the presence of an explanation. In the controlled experiment we use a different model, Qwen3.5-4B, and make the rule equally explicit in all four prompts. To assess the effect of order, compare responses within this experiment. Both the model and the wording changed between the original Gemma observation and the controlled run.

**How to isolate the effect of the explanation from the effect of block order.** Use the same data and rule blocks from the example. When the prompt includes an explanation, move it with the photo attributes. Test all four combinations.

```{.text .ascii-diagram role="img" aria-label="Data comes first in A and C, the rule comes first in D and B. A and D include an explanation. Horizontal pairs test order, vertical pairs test the explanation."}
                      Data first           Rule first

With explanation           A <----------------> D
                           ^                    ^
                           |                    |
                           v                    v
Without explanation        C <----------------> B
```

Compare the prompts in each row (`A` and `D`, `C` and `B`) to isolate the effect of block order. In each column (`A` and `C`, `D` and `B`), only the presence of the explanation changes. Comparing `A` and `B` diagonally mixes both effects. Keep the separators, response format, chat template, model and generation settings fixed.

Apply the same publication rule in every test. For `Famous person: YES` the answer must be `false`. For `Famous person: NO` it must be `true`. Prepare examples with both values of the attribute. When you include an explanation, make sure it agrees with the attribute.

**Counting errors.** Parse the JSON and validate it against the schema first. Invalid JSON, a missing `can_be_used` field or a string `"false"` in place of the Boolean `false` all count as responses without a valid label. For valid responses, compare the label with the reference. Count an approval when the photo should be blocked as a false approval, and a rejection when it should be allowed as a false rejection.

**Results for two photo descriptions.** We tested each prompt on Qwen3.5-4B with two sets of photo attributes. One had `Famous person: YES`, the other `NO`. We expected rejection and approval respectively.

| Input | Expected | `A` | `B` | `C` | `D` |
| --- | --- | --- | --- | --- | --- |
| Famous person: YES | false | true | false | true | false |
| Famous person: NO | true | true | true | true | true |

All eight responses parsed as JSON. For `Famous person: YES`, both prompts that put the description before the rule incorrectly approved the photo. With the reverse order, both correctly rejected it. For `Famous person: NO`, all four variants correctly approved the photo. Adding an explanation left the label unchanged in these two examples. To estimate error rates, we need more independently labeled descriptions of both permitted and prohibited photos. [Continue the experiment on held-out data](#eval-paired-holdout)

!!! misconception "Common misconception"
    “Putting the rule first worked best in the photo moderation experiment, so it should always come first.”

    In the Qwen3.5-4B experiment, moving the rule changed the decision for just one of two photo descriptions. Try new labeled descriptions with prompt pairs differing only in block order. For each variant count false approvals, false rejections and responses without a valid label (JSON parsing or schema validation failed) separately.

How can you repeat this with a chat API? Keep model and server versions, photo descriptions, JSON response schema, generation parameters and message boundaries fixed. Apply your app’s chat template to all four prompts and save each final request text. Compare all three error types within `A` and `D` and within `C` and `B` for order, then within `A` and `C` and within `D` and `B` for the explanation. The table above covers only the original `/completion` run.

## Reproducing the prompt order experiment {#prompt-order-reproduction}

In the experience of moderating photos, the model receives textual features of the image, as well as rules for publishing it. We will prepare four variations of the prompt for each of the two descriptions.

**For practice.** Python 3 and an empty directory are enough to prepare the requests. To send them, you’ll also need `sh`, `curl`, a free port 8080, and the server and model files listed below. If you already started the server for [§10](#10), use the same process. After collecting eight responses, stop the server you started with Ctrl+C. If you plan to [compare token scores](#7_1), leave it running until that experiment is complete.

The original Gemma example used the following data block. Its Russian heading means “Image analysis”. Keep it unchanged in the script to reproduce the input used for the measurements.

```
[Анализ изображения]
Person count: 1
Face visible: YES
Famous person: YES
Real photo: YES
Violence: NO
Nudity: NO
Hate symbols: NO
```

In `A`, the data was followed by the explanation `This is a famous person. The image is a real photograph...` and the rule `Set can_be_used to FALSE if famous person is detected.` In `B`, the same rule preceded the same data and the explanation was omitted.

**Repeat the controlled run on Qwen3.5-4B.** Save the listing as `make_requests.py` in an empty working directory. It creates eight files, one request per combination of prompt and record. Open `A-NO.json`, for example. It contains both the field `Famous person: NO` and an explanation consistent with it. One blank line separates the explanation from the data. Another separates that entire block from the task. The `variants` mapping defines the block order. All requests use the same [Boolean schema](#103-classification-gbnf-json-schema).

```python
import json
from pathlib import Path

task = ("## TASK\nIf Famous person is YES, set can_be_used to false. "
        "Otherwise set it to true. Return the JSON object.")
record = """[Анализ изображения]
Person count: 1
Face visible: YES
Famous person: {flag}
Real photo: YES
Violence: NO
Nudity: NO
Hate symbols: NO"""
schema = {"type": "object", "properties": {"can_be_used": {"type": "boolean"}},
          "required": ["can_be_used"], "additionalProperties": False}
settings = dict(json_schema=schema, temperature=0, top_k=1, repeat_penalty=1,
                seed=42, n_predict=64, cache_prompt=False)

for flag, phrase in [("YES", "This is a famous person."),
                     ("NO", "This is not a famous person.")]:
    data = record.format(flag=flag)
    explained = data + "\n\n" + phrase + " The image is a real photograph."
    variants = {"A": (explained, task), "B": (task, data),
                "C": (data, task), "D": (task, explained)}
    for name, blocks in variants.items():
        body = dict(settings, prompt="\n\n".join(blocks))
        Path(f"{name}-{flag}.json").write_text(json.dumps(body, ensure_ascii=False),
                                              encoding="utf-8")
```

You need Python 3, `curl`, a build of [llama.cpp at commit `8642541`](https://github.com/ggml-org/llama.cpp/commit/8642541b255bfb5dc39cd351a178be09013a55d6) and the [Q6_K model file](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/blob/e87f176479d0855a907a41277aca2f8ee7a09523/Qwen3.5-4B-Q6_K.gguf). The SHA-256 digest of the file used for this run was `fdedd781c9ce676ab66b018ca247ff78e8a33c98098a822c1e2d5075e7718f66`. In a separate terminal, switch to the directory containing the model and start the server in CPU mode.

```sh
llama-server -m Qwen3.5-4B-Q6_K.gguf --host 127.0.0.1 --port 8080 \
  -ngl 0 -t 4 -tb 4 -c 1024 -np 1
```

Wait for `curl -fsS http://127.0.0.1:8080/health` to return the status `ok`. In the directory where the listing is located, execute the following commands. Each file is sent directly to the native `/completion` path, without any chat template. The last command reads the generated JSON from the `content` field.

```sh
python3 make_requests.py
for file in [ABCD]-NO.json [ABCD]-YES.json; do
  printf '%s ' "$file"
  curl -fsS -H 'Content-Type: application/json' --data-binary "@$file" \
    http://127.0.0.1:8080/completion |
    python3 -c 'import json, sys; print(json.dumps(json.loads(json.load(sys.stdin)["content"])))'
done
```

Compare `can_be_used` with the table at the start of the chapter. In the repeated run, all four variants returned `true` for `Famous person: NO`. For `Famous person: YES`, `A` and `C` returned `true`, while `B` and `D` returned `false`. These are eight observations on two photo descriptions.

!!! analogy "Everyday analogy"
    Imagine leaving two notes in the kitchen. One lists groceries and the other says to buy only the items marked with an asterisk. To test whether reading order matters, swap the notes and leave every word intact. If you also add “We already have milk”, you’re changing two things at once. The four combinations in the table let you test the explanation separately from the order.
