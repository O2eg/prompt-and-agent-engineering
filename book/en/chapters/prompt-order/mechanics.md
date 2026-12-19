# How the order of instructions and data can change an answer {#3-llm}

Compare [prompts `A` and `D`](#2) for photo moderation. `A` gives the photo’s attributes and an explanation first, followed by the publication rule. `D` puts the same rule before the same data. If you’re jumping straight to the numbers, a [logprob](#20-token-probability-log-probability) is the logarithm of the probability of the next token given the prefix. You can read the table without running a server.

At the first token of the response, the model receives the entire prompt that fits within the working context. In the transformer, the position within the prompt takes into account the earlier available positions. The rearrangement changes both the positions of words and the order in which the words were placed before them. Therefore, even when the set of words is the same, the scores for the next token can differ.

When processing the prompt (prefill), calculations for multiple positions can be performed in parallel with the label. During the generation of KV-cache, you can reuse the already calculated keys and values. Even if the publication rule is specified after the description of the image, the model still recognizes the image during the response generation process, as long as it’s within the context. The fact that caching is used doesn’t indicate which label the model will prefer.

## What the truncated prompt reveals about a model error {#5-attention-}

If the model allowed the publication of the photo despite the prohibition, then first check whether the rule regarding publication still applies in the text that the model received. If the rule still applies, then one incorrect answer cannot be used to determine what weight the model assigned to that statement.

When calculating the attention for a given token, each “attention head” distributes weights among the positions that are available to it. After softmax normalization, the sum of weights for the selected position (one row of the attention matrix) equals one. Another “head”, “layer”, or position will have its own distribution of weights. The weights are recalculated for each request, including the positions where responses are generated.

Therefore, the metaphor “data was exhausted before the model could read the rule” is misleading. The real hard limit is the length of the available context. If the early block is removed during truncation, the model will indeed not be able to see it. Write down the final prompt after templating, and check the number of tokens before interpreting the result. [Scaled dot-product attention](https://arxiv.org/abs/1706.03762)

## Tracing an incorrect photo publication decision {#6_1}

According to the conditions of this example, it is prohibited to publish photographs of famous people. In the case where `Famous person: YES` is true, the logical value expected in the `can_be_used` field is `false`. However, the application showed “allowed”. Start with the actual input of the model after replacing the template and trimming it. Then open the original response before processing it by the application.

```{.text .ascii-diagram role="img" aria-label="If a field or rule is missing, check how the input is assembled. Check JSON and the label type in the raw response. Boolean true indicates a classification error. For false, investigate the application."}
Did the model receive the YES field and the rule?
  +-- no --> check the template and truncation
  v yes
Does the raw response parse as JSON?
  +-- no --> parse error
  v yes
Value of can_be_used
  +--> missing field or wrong type (e.g. "false") --> schema error
  +--> true  --> false approval
  +--> false --> correct label, check the application code
```

A valid JSON allows both the string `"false"` and the logical value `false`. Check the type of the `can_be_used` field. If the model returns the expected logical value `false`, verify how the application processes the response and outputs a solution. If the model returns a logical `true` for the removal of a known person, despite the prohibition on publication, check whether the error occurs repeatedly in pairs where only the blocking feature changes.

It’s not possible to determine the cause of the error based on just one response. When comparing the requests, check what else has changed along with the order of the blocks.

## What affects classification when you rearrange prompt blocks {#4}

<span id="41-recency-bias"></span>**The position of the desired fragment in the query.** In the work *Lost in the Middle*, responses were analyzed for multiple documents, and the search for values based on keys was conducted. In several models, the results worsened when the desired fragment was located in the middle of a long input. The position of the information needed to generate a response was also tested. From these experiments, no optimal order of instructions for a short classifier could be determined. [Liu et al., Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/)

<span id="42-instruction-locking"></span>**Priority of rules.** The phrase “consider the fame of the person” allows for several interpretations. The formulation “If the person is famous, always return `false`” provides a clear and unambiguous label. Later text can still influence the outcome. You can check whether the rule is followed by examining a pair of records that differ only in the value of this feature.

<span id="43-signal-majority-effect"></span>**Adjacent fields.** In the moderation example, features like `Violence: NO` and `Nudity: NO` are consistent with the allowed levels of restriction. However, `Famous person: YES` requires a prohibition. The number of characters for each type of label does not determine the weight of the rule. To test the impact of additional fields, add them to the same entries and compare the labels with the reference standard.

### Describing a photo in prose or as a set of fields {#44-vs-framing-effect}

<span id="a-narrative-framing"></span>The description says that the photograph shows a famous person. <span id="b-structured-framing"></span>If the source confirms this, you can encode it as `Famous person: YES`. If the source says only “possibly a famous person”, preserve that uncertainty when you turn the description into fields. See the [classification template](#11_1).

<span id="45-anchor-effect"></span>**The beginning and end of the request.** For a quick classification, it’s convenient to first specify the criteria for decision-making, and then provide one object for classification (for example, a rule for publishing and describing a single photograph). For requests involving longer documents, Anthropic recommends placing the document at the beginning of the message, while the task or question is placed closer to the end. Both approaches can be tested with your own data. When comparing, change the order of the blocks within a single message, and keep the roles system/user intact. [Anthropic’s recommendations for long contexts](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#long-context-prompting)

## Finding the first token where the responses diverge {#7_1}

If, under one order of blocks, the model allowed the publication of a photograph, while under another order, it prohibited it, find the first position where the answers differ. Compare the logprobs of the tokens at this position.

Suppose the application requests an object with only one field called `can_be_used`. In both cases, compare the scores for continuation after the same prefix, such as `{"can_be_used":`.

!!! analogy "Everyday analogy"
    Imagine that two navigators are leading you down a single street until you reach a crossroads. One suggests turning, while the other recommends continuing straight. It’s easier to compare their choices at this crossroads. After three turns, each of them has already started planning their own route from a different point.

### Step 1. Put the photo description before the publication rule {#_12}

In prompt `A`, put the photo attributes and description before the publication rule. Save the exact prompt the model received and the raw response before the application processed it. If the inference runtime returns logprobs, find the first token where the valid continuations for `true` and `false` diverge. Account for the space after the colon and how this model tokenizes the text.

### Step 2. Move the publication rule to the start of the prompt {#_13}

For prompt `D`, move the publication rule ahead of the photo description. Keep the wording and generation settings from `A` and run the model again. In both runs, the model generates the start of the response itself. The script below finds the first position where the token IDs in the two responses differ. It shows how the model scored the possible next tokens after the prefix shared by both responses.

Look at the text represented by the tokens at that position. Suppose one response has a single token `␠true` immediately after the colon. The ␠ symbol stands for a space within the token. In the other response, the space and `true` are separate tokens. The token sequences already differ, yet the field has the same value. This difference alone tells us nothing about the choice between `true` and `false`.

If you need to estimate the probability of a complete sequence, for each token, take its logprob, taking into account all the previous tokens as well. The sum of these numbers will give you the log-likelihood of the entire sequence.

**Where `A` and `D` diverge.** In the [controlled experiment](#2) both prompts contained an explanation and `Famous person: YES`. The rule required `false`. For this measurement we repeated the requests with [the same Qwen3.5-4B Q6_K model and llama.cpp build `8642541`](#prompt-order-reproduction). In both answers the first five tokens spelled `{"can_be_used":`. The sixth token differed.

The table shows two candidates from `completion_probabilities[5].top_logprobs`. Values are rounded to three decimal places.

| Block order | logprob `␠true` (ID 804) | logprob `␠false` (ID 867) | Result |
| --- | --- | --- | --- |
| `A`. Data → rule | −1.470 | −1.953 | `true` (incorrect) |
| `D`. Rule → data | −2.246 | −0.421 | `false` (correct) |

**How to read the numbers.** A logprob is the natural logarithm of the probability of a possible next token. The closer the number is to zero, the more likely the token. In `A`, `␠true` led. After rearranging the blocks in `D`, `␠false` led. Its probability rose from `exp(−1.953) ≈ 14.2%` to `exp(−0.421) ≈ 65.6%`.

The scores are measured **before filtering**. Other tokens, including other whitespace variants, carry some probability, so these two probabilities need not sum to 100%. With greedy decoding, 65.6% does not predict 66 rejections in 100 runs. Check whether a rejection is correct against the publication rule.

**Repeating the measurement.** Keep the server from the [controlled experiment](#prompt-order-reproduction) running. Save the code as `compare_scores.py` next to the request files and run `python3 compare_scores.py`. The option `n_probs=10` requests up to ten candidates per step, and `post_sampling_probs=False` selects scores before the samplers run. [llama-server response format](https://github.com/ggml-org/llama.cpp/blob/8642541b255bfb5dc39cd351a178be09013a55d6/tools/server/README.md#L618-L676)

```python
import json
from pathlib import Path
from urllib.request import Request, urlopen

def run(name):
    body = json.loads(Path(name).read_text(encoding="utf-8"))
    body.update(n_probs=10, post_sampling_probs=False)
    request = Request("http://127.0.0.1:8080/completion",
                      data=json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=120) as response:
        return json.load(response)["completion_probabilities"]

a, d = run("A-YES.json"), run("D-YES.json")
for i, (left, right) in enumerate(zip(a, d)):
    if left["id"] != right["id"]:
        print(i, repr("".join(t["token"] for t in a[:i])))
        for name, step in [("A", left), ("D", right)]:
            print(name, repr(step["token"]))
            for t in step["top_logprobs"]:
                print(t["id"], repr(t["token"]), round(t["logprob"], 3))
        break
else:
    print("No differing token in the positions compared.")
```

The script finds the first discrepancy based on the ID, and then prints the index, the common prefix of the responses, the selected tokens, and the candidates for each request. In this case, the index is 5. It may change depending on the tokenization method used. If the desired candidate is not in the list, increase `n_probs`. Not being in the first ten positions does not mean there is no probability of success.

**If the script prints `No differing token in the positions compared.`,** check the lengths of the two answers as well. The loop over `zip(a, d)` stops when the shorter list ends. For example, the ID sequences `[7, 9]` and `[7, 9, 12]` match in the first two positions. The loop never compares the third.

To see the number of positions, add `print(len(a), len(d))` before the loop. If the lengths differ, compare the complete responses from the server and the reasons for the stoppage. To do this, save the result of `json.load(response)` in a variable inside `run`, before extracting `completion_probabilities` from it.

### Testing the effect of prompt order on another model {#12}

It’s impossible to predict, based on the number of parameters in the model, where it’s better to place the classification rule - before or after the description of the object. The results are influenced by various factors, including the training for following instructions, the chat template, the tokenizer, the length of the input, and the way it’s decoded. For models that combine experts, it’s also important to distinguish between the total number of parameters and the number of active parameters per token.

When transferring the prompt to another model, repeat the comparison of the two orders of blocks using the same descriptions of photographs with known solutions provided by the modulators. Save the results in a Markdown protocol file, for example, `md_protocols/20261210T093000Z-prompt-order-eval.md`. Write down the exact name and revision of the model, the method of quantization, the message template, and the parameters for generation. Compare the false permissions and false restrictions separately. The rule for choosing the order can be formulated for the tested models and the conditions of this test.
