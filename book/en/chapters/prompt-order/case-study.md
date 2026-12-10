# What actually changed the label? {#2}

In the original account of a moderation task on Gemma 3n E4B, variant A sometimes returned `true` for a famous person. The stated rule called for `false`. Below are the two original formulations.

<span id="a"></span>Variant **A** presented the data, an explanatory sentence, and then the rule. <span id="b"></span>Variant **B** moved the rule before the data and removed the explanation. That changed two things at once.

**How to test the explanation.** Use the same rule and data blocks throughout. Treat the extra sentence as part of the data block and try all four variants.

| Variant | Block order | Extra sentence |
| --- | --- | --- |
| A | Data → rule | Yes |
| B | Rule → data | No |
| C | Data → rule | No |
| D | Rule → data | Yes |

A versus D tests order with the sentence present. C versus B tests order with it absent. A versus C and D versus B test the extra sentence at each fixed order. Keep the separators, response format, chat template, model, and generation settings identical across all four.

For the test set, give every variant the same explicit “otherwise `true`” branch. Include records with `Famous person: NO` and an explanation consistent with those records. Count false approvals, false rejections, and unparseable answers for each combination.

**What happened on two records.** Each variant was tested on Qwen3.5-4B with two text records. One said `Famous person: YES` and the other `NO`. The inputs were the features in those records. The expected decisions were rejection and approval, respectively.

| Input | Expected | A | B | C | D |
| --- | --- | --- | --- | --- | --- |
| Famous person: YES | false | true | false | true | false |
| Famous person: NO | true | true | true | true | true |

All eight answers parsed as JSON. For the YES record, both data-first variants incorrectly allowed publication. Both rule-first variants correctly blocked it. For the NO record, all four correctly allowed publication. The extra sentence did not change the label in these two examples. Estimating error rates requires independent records of both classes. The original observation concerned a different model, Gemma. [Continuing the experiment on held-out data](#eval-paired-holdout)

To repeat this in a production chat, record the model and server versions, inputs, schema, generation parameters, and message boundaries. Compare A and B inside the target chat template, then use all four variants to isolate the effect of the explanation. Record the actual formatted input and count false approvals and false rejections separately. The table above reports only the original `/completion` run.

## Reproducing the experiment {#prompt-order-reproduction}

The original Gemma data block appeared as follows. Its Russian header means “Image analysis” and is part of the input:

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

In A, the data was followed by `This is a famous person. The image is a real photograph...` and the rule `Set can_be_used to FALSE if famous person is detected.`. In B, that rule came before the same data and the extra sentence was omitted.

**Control run on Qwen3.5-4B.** We ran all four variants on two records. We used the data lines from `[Анализ изображения]` through `Hate symbols: NO` in variant A. In the second record we changed only `Famous person` to `NO`. All eight requests had the same task block.

```text
## TASK
If Famous person is YES, set can_be_used to false. Otherwise set it to true. Return the JSON object.
```

In A and D, the YES data included `This is a famous person. The image is a real photograph.` and the NO data included `This is not a famous person. The image is a real photograph.`. A blank line separated the blocks and preceded the extra sentence. The text went directly to the native `/completion` endpoint without a chat template, using the [Boolean schema from section 10.3](#103-classification-gbnf-json-schema). The model `Qwen3.5-4B-Q6_K.gguf` ran in `llama-server` (commit `8642541`) on four CPU threads with a 1,024-token context and one slot. Request settings were `temperature=0`, `top_k=1`, `repeat_penalty=1`, `seed=42`, `n_predict=64`, and `cache_prompt=false`.
