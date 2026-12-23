# Choosing the next token {#sampling}

[Logits](#logits) let you rank candidate tokens. To sample at random you need probabilities. After filtering the candidates, you can use [softmax](#softmax) to convert their scores into probabilities.

## Greedy decoding and random sampling {#greedy-sampling}

A token is a fragment of text, such as a word, a part of a word, or a symbol. At each step, the model assigns numerical scores to possible continuations. The filter can exclude certain candidates. The decoder selects the next token from the remaining ones.

**Greedy decoding** selects the token with the highest overall score. When the scores remain unchanged, and there is only one leader, the choice is straightforward. In long texts, this mode can sometimes lead to repetitions.

In **random sampling**, the probability of selecting a particular token is determined by the distribution after applying the decoder’s settings. For example, if a token still has a 20% chance of being selected, then when this step is repeated on the same data, it will be selected on average once in five attempts.

!!! analogy "Everyday analogy"
    Suppose that there are still two dishes left in the menu. If the final probabilities are 0.8 and 0.2, then with a random selection, the second dish might sometimes end up on the table. With a greedy selection, you will get the first dish.

**Quick tour · 4/5** · [Find out why the JSON was cut short →](#11-temperature00-top_k1-grammar)

## How filters affect token selection {#sampling_1}

When choosing the next token, each filter operates only on candidates that passed the previous filters. For example, if Top-K has already reduced the list to five tokens, the next Top-P will only select from these five tokens.

!!! distinction "Commonly confused terms"
    - **[Temperature](#21-temperature){.term-link}** changes the relative probabilities of remaining candidates. Lowering a positive temperature increases the leader’s advantage.
    - **[Top-K](#22-top-k){.term-link}** caps the number of highest-scoring candidates. With `top_k = 3`, three of ten remain.
    - **[Top-P](#23-top-p-nucleus-sampling){.term-link}** takes tokens in descending probability order until the sum reaches or exceeds the threshold. At 0.9, a single token with probability 0.95 suffices. For ten equally likely tokens, nine remain (`9 × 0.1 = 0.9`).

Other controls include [Min-P](#24-min-p){.term-link}, which filters low probabilities relative to the leader, and [Repeat Penalty](#51-repeat-penalty){.term-link}, which changes scores for previously seen tokens.

Next, you can [compare two orders of filters](#91), or [proceed to create the prompt](#task-acceptance).
