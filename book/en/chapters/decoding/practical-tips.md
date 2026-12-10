# 13. Practical tips {#13}

## 13.1 A minimal configuration {#131}

Start with the recommendations for your model. If several options are available, [choose a starting mode for the task](#12-summary) and test it on identical inputs.

## 13.2 Troubleshooting {#132}

| Symptom | First check | An experiment that distinguishes causes |
| --- | --- | --- |
| A phrase or paragraph repeats | Look for repetition in the input or examples and verify the chat template | On one input, compare the baseline with a change to just one penalty. Check that necessary repeats survive. |
| The text loses coherence | Check template, source data, quantization, and sampling settings | Start with a short, known example using the recommended template. Then vary temperature. |
| JSON cuts off | Inspect the stop reason, output limit, and completeness of the received stream | Save raw output and the stop reason. Parse the completed object. |
| A response field is empty | Does the source contain the value? Does the schema permit an empty string? | Compare two records, one with the value and one without. |
| The model “forgot” a fact | Did the passage reach the actual input after selection and truncation? | Move the same fact closer to the question within the same limit. If absent from the input, fix context assembly. |
| Answers are identical | Check greedy mode, a fixed seed, and the number of valid candidates | Compare the permitted alternatives and run parameters before changing the model. |

## 13.3 A/B testing parameters {#133-ab}

When tuning for production:

1. Fix the `seed` for reproducibility.
2. Prepare [a tuning set and a separate test set](#eval-paired-holdout). The number of independent records and rare-class examples determines the precision of your estimate.
3. Vary **one** parameter at a time.
4. Measure accuracy, format compliance, length, and diversity as appropriate.
5. Avoid optimizing for individual examples.

!!! analogy "Everyday analogy"
    When refining a cake recipe, change one thing at a time, such as oven temperature or the amount of sugar. Otherwise, you cannot tell which change helped. Ask several people to taste it, perhaps twenty, instead of treating one person’s opinion as representative.

---
