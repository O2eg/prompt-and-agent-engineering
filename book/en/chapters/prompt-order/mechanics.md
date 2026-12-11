# Why order can change the answer and how to diagnose an error {#3-llm}

Before generating the first answer token, the model receives the entire prompt that fits in its working context. In a causal transformer, each prompt position can use earlier accessible positions. Reordering words changes both their positions and which words precede them. The next-token scores can therefore change even when the words themselves are identical.

During prompt processing (prefill), a causal mask allows multiple positions to be computed in parallel. During generation, the KV cache reuses keys and values already calculated. A rule late in the prompt is available when the answer is generated. Caching by itself does not predict which label the model will favor.

## What did the model see? {#5-attention-}

In ordinary attention, each head computes weights over the positions available to it for a given query position. After softmax, the weights in that row sum to one. Another head, layer, or position has its own distribution. Weights are calculated for each query, including the positions at which the model generates the answer.

It is misleading to say that “the data used up the budget before the model read the rule.” Context length is a real hard limit. If truncation removed an early block, the model really cannot see it. Record the final templated prompt and count its tokens before interpreting a result. [Scaled dot-product attention](https://arxiv.org/abs/1706.03762)

## Diagnosing a wrong label {#6_1}

If `Famous person: YES` receives `can_be_used: true` against the rule, the classification is wrong. The answer can still be valid JSON. Check three things separately.

1. **Input.** Did the field and the rule reach the model after templating and truncation?
2. **Output.** What value and JSON type did the raw response contain? An application may handle the string `"false"` differently from the Boolean `false`.
3. **Comparison.** Does the error recur on labeled pairs that differ only in the blocking feature?

One wrong answer cannot establish what role order, wording, or decoding settings played.

If the error recurs, check what other conditions changed along with block order.

## What might have influenced the result? {#4}

<span id="41-recency-bias"></span>**Position of the evidence.** *Lost in the Middle* studied answering questions over multiple documents and looking up values by key. For several models, performance fell when the relevant passage was in the middle of a long input. The experiment varied the position of evidence needed for the answer. It does not establish an optimal instruction order for a short classifier. [Liu et al., Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/)

<span id="42-instruction-locking"></span>**Rule priority.** “Consider whether the person is famous” leaves room for interpretation. “If the person is famous, always return `false`” specifies one expected label. Subsequent text can still influence the answer. Test compliance on a pair of records that differ only in that feature.

<span id="43-signal-majority-effect"></span>**Neighboring fields.** In the moderation example, `Violence: NO` and `Nudity: NO` are consistent with allowing publication, while `Famous person: YES` requires rejection. Counting fields does not determine rule priority. Add potentially irrelevant fields one at a time to otherwise identical records and compare the results with the expected labels.

### Descriptions and fields {#44-vs-framing-effect}

<span id="a-narrative-framing"></span>Suppose a description says, “The photograph shows a famous person.” <span id="b-structured-framing"></span>A confirmed description can support `Famous person: YES`. If the source says only “possibly a famous person,” preserve that uncertainty when extracting fields. See the [classification template](#11_1).

<span id="45-anchor-effect"></span>**The beginning and end of a request.** For a short classification task, one convenient starting point is the rule followed by one record. For questions over long documents, Anthropic recommends placing documents first and the task or question near the end for Claude. Try both on your own data. When comparing block order, swap blocks within a single message and keep system/user roles fixed. [Anthropic’s long-context guidance](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#long-context-prompting)

## When token-level diagnostics help {#7_1}

If final labels don’t explain an error, compare the scores at the first point where the candidate continuations diverge.

Suppose the application requests an object with just the field `can_be_used`. In both variants, compare continuation scores after exactly the same response prefix, such as `{"can_be_used":`.

### Step 1. Data before the rule {#_12}

Record the exact input and output. If the runtime returns log probabilities, locate the first token where the valid continuations `true` and `false` differ. Account for the space after the colon and the tokenizer used by this model.

### Step 2. Rule before the data {#_13}

Swap only the complete blocks. Supply the same response prefix and compare scores for the same continuations. For a multi-token label, add the conditional log probabilities of all its tokens to score that particular string. Different whitespace can produce different strings for the same JSON value.

Determine whether the server reports scores before or after masks, penalties, and filters. The frequency of `true` over repeated samples and a single token’s probability at a fixed prefix answer different questions. Our [control run](#2) recorded only final labels. Attributing the difference to specific probabilities requires a separate token-score measurement.

### Moving to another model {#12}

Parameter count alone does not determine where to put the rule. Instruction training, chat template, tokenizer, input length, and decoding method all affect the result. For mixture-of-experts models, also distinguish total parameters from parameters active per token.

When porting the prompt, repeat the paired comparison on the same labeled set. Save the results in a Markdown log, for example `md_protocols/20261210T093000Z-prompt-order-eval.md`. Record the exact model and revision, quantization, template, and settings. Compare false approvals and false rejections separately. State conclusions about order for the models and conditions you actually tested.
