# A closer look at measuring response quality {#eval-statistics}

Use this section to judge how reliable a prompt comparison is, pick a metric for code generation or decide which answers need human review. In the [example with 100 support tickets](#eval-paired-holdout), the new prompt corrected 15 answers and introduced 5 errors. The net gain was 10 percentage points.

**How stable is that estimate?** Suppose you tested the old and new prompts on the same 100 customer tickets. Each ticket gives you a pair of results. Did the model answer correctly with the old prompt? Did it answer correctly with the new one?

In a paired bootstrap, pick a ticket at random, record both results for that ticket and return it to the pool. Draw 100 times in total. The same ticket may appear several times in the sample, while others may never appear. Calculate the difference in accuracy for this sample. The code below repeats the experiment 10,000 times and uses the resulting differences to estimate a 95% percentile bootstrap interval.

!!! analogy "Everyday analogy"
    Imagine a box of 100 cards. Each card shows two scores for the same piece of work, one under the old scoring system and one under the new one. Draw a card, write down both scores and put it back. Repeat until you’ve made 100 draws. Some cards will come up several times and others won’t come up at all. The two scores always stay together.

**For this exercise.** Use the [comparison of two prompts on the same 100 tickets](#eval-paired-holdout). Both versions were right on 70 tickets and wrong on 10. Those 80 contribute zero to the difference. On the other 20, the new prompt fixed 15 errors and turned 5 correct answers into errors. Save the code as `bootstrap.py` and run `python3 bootstrap.py`. It includes all the data and uses only the Python 3.12 standard library.

```python
from random import Random

# One ticket's contribution to the accuracy difference across 100 tickets, in percentage points.
changes = [0] * 80 + [1] * 15 + [-1] * 5
rng = Random(42)
gains_pp = []
for _ in range(10_000):
    sample = rng.choices(changes, k=len(changes))
    gains_pp.append(100 * sum(sample) / len(sample))
gains_pp.sort()
print(gains_pp[249], gains_pp[9749])  # 2.0 19.0 percentage points
```

Each number in `gains_pp` represents the change in the percentage of correct answers per repeated sampling. After sorting from left to right, the smallest changes appear on the left, while the largest changes appear on the right. To obtain the central 95% of the results, we need to find the boundaries at 2.5% and 97.5%.

With 10,000 values, the positions are `10,000 × 0.025 = 250` and `10,000 × 0.975 = 9,750`. Here we take the 250th and 9,750th values in sorted order. Python counts from zero, so we use indices `249` and `9749`.

The range of +2 to +19 percentage points indicates how accurately the increase in the proportion of correct answers could be estimated for this sample. In our calculations, we assumed that the requests were independent of each other. If several messages pertain to the same request, then for each random selection, take the entire request along with all its messages. When the audience changes, a new check is required. In [the experiment with block order](#2), eight generations were obtained using two descriptions of the photographs. Repeating the process with a different seed helps to understand the spread of responses at a familiar input, but the number of independent inputs remains the same. [Statistical comparison in NLP](https://aclanthology.org/P18-1128/)

## Automated rubrics for an LLM judge {#53-eval-rubrics data-toc-label="Rubrics for an LLM judge"}

Suppose the operator is asking for information about the status of order A-17 in the store Passage. Convey the question to the models, along with the verified response and a description of this order at the time of the request. If there is no information available, clearly state that fact. In this task, **the entire response** is accepted. The response should indicate the status of the order. The order number and store can be omitted, but if they are specified, they must match the information requested in the request. For additional details (such as delivery date), data for verification is also required.

```
Apply the conditions in order. Choose the first applicable decision.
1. reject - no status, or the answer explicitly names a different order or store.
2. reject - at least one claim about the order contradicts the reference data.
3. human_review - no contradiction, but the data cannot verify the status at
   the time of the request or at least one other claim about the order.
4. accept - the status and every other claim about the order are confirmed.

Explain your decision. Rate each property of the answer on a scale of 1–5.
If you find a definite error, account for it in the accuracy score.
If you find no errors but cannot verify accuracy, set accuracy to null.

1. ACCURACY: Are all claims factually correct?
   5 = all facts are correct
   3 = minor inaccuracies
   1 = major factual errors

2. COMPLETENESS: Does the answer cover all aspects of the question?
   5 = complete answer
   3 = the main points are covered but details are missing
   1 = incomplete or off topic

3. FORMAT: Does the answer match the requested format?
   5 = exact match
   3 = minor deviations
   1 = wrong format

Return one JSON object with the fields decision, reason, accuracy, completeness, format.
```

Consider a factual error. The Passage store lists order A-17 as “Shipped”, but the model says “Ready for pickup”. Even with scores of 1 for accuracy, 5 for completeness and 5 for format (an average of 3.67), the verdict is `reject`. Scores for completeness and format help us choose among acceptable answers.

```{.text .ascii-diagram role="img" aria-label="Reject a missing status, a reference to the wrong order or store, or a contradicted fact. If no facts are contradicted but some cannot be verified, ask a human. Accept when all checks pass."}
Does the answer state a status?
  +-- no ----------------------------------> reject
  v yes
Does it name a different order or store?
  +-- yes ---------------------------------> reject
  v no
Does any claim conflict with the order data?
  +-- yes ---------------------------------> reject
  v no
Is every claim about the order confirmed?
  +-- no ----------------------------------> human_review
  v yes
accept
```

**If the model-judge doesn’t have any records of orders in the accounting system, what responses can it still reject?** Compare three responses to the question “What is the status of A-17 in the ‘Passenger’ store?” The response “I’ll check later” results in a `reject` because there is no status available. The response “A-71 has been sent” also results in a `reject` because it’s a different number. The response “A-17 has been sent” results in `human_review` and `accuracy: null`, because it’s not possible to check the status yet.

**What to do with the promise of delivery?** Suppose the model replies with “A-17 has been sent; delivery will occur today.” This record confirms that the delivery has taken place. If there is no information regarding the delivery date, the judge chooses `human_review`. If the carrier confirms that the delivery will be postponed to tomorrow, the judge chooses `reject`. For `accept` to be accepted, both claims need to be confirmed.

!!! analogy "Everyday analogy"
    The courier checks the address. The package is addressed to house number 8, but the label indicates house number 6. Even if the packaging is perfect, it won’t help pass the inspection. And if the number on the label is blurred due to rain, then the address needs to be confirmed. In the first case, the discrepancy has been identified. In the second case, there’s still no data available for resolving the issue.

Ask two people to independently evaluate the same answers using the rules for the judge model. First, analyze the cases where people chose different solutions. Then compare the solutions of the judge model with the agreed evaluations of the people, especially in those situations where it’s difficult to decide between deviating from the standard answer and manual verification.

## Choosing a metric for evaluating responses {#53-eval-metrics data-toc-label="Response quality metrics"}

| Task | Metric | What it measures |
| --- | --- | --- |
| Classification | Accuracy, precision, recall, F1 | The proportion of correct labels, the accuracy of positive predictions, the completeness and harmonic mean of precision and recall. [Calculation based on 100 reviews](#48-safety-filter-content-moderation) |
| Data extraction | Exact match and token-level F1 | Exact Match checks whether the entire extracted text matches the reference standard. F1, for tokens, indicates how many tokens matched, and how many were incorrect or missing. |
| Summarization | ROUGE-L, BERTScore | ROUGE-L uses the most common sub-sequences. BERTScore compares the contextual representations of tokens. |
| Code generation | pass@k | Estimating the probability that at least one of the k solutions to the problem will pass all of its tests |
| Open-ended questions | LLM judge with a rubric | A model scores the response against specified criteria |
| Expert review | Human evaluation | Human reviewers follow agreed guidelines |

**F1 for a single class.** In §48, the filter detected 8 violations (TP), blocked 4 legitimate reviews (FP) and missed 2 violations (FN). For the “violation” class, precision is `8/12` and recall is `8/10`. You can calculate their harmonic mean directly from the confusion matrix.

`F1 = 2 × TP / (2 × TP + FP + FN) = 16 / (16 + 4 + 2) ≈ 72.7%`.

According to the formula, it can be seen that both unnecessary blocking and omitted violations increase the denominator. If the consequences of these errors vary significantly for your task, then when choosing a model, consider each type of error separately.

Suppose the model has generated five solutions to a problem. Two of these solutions passed all the tests, while three of them contained errors in their calculations. If we choose two different solutions from these ten pairs, then there are only three pairs that consist of two unsuccessful solutions. The score for pass@2 is equal to `1 − 3/10 = 0.7`. In general, for n solutions and c successes, the score is given by `1 − C(n−c, k)/C(n, k)`, where the numerator is taken to be zero when n−c < k. For a set of problems, the scores are averaged over each problem. [HumanEval metric](https://arxiv.org/abs/2107.03374)

Involve people where the cost of making mistakes is high, where standards are subjective, or where automatic verification only covers a portion of the results. For verifying the format, a validator is often sufficient. For the tone of the response and for referring to sources, determine in advance which cases need to be verified manually and by which category they fall under.

Keep [the prompt version](#58-prompt-versioning){.term-link} along with the evaluation results, so that we can return to the verified formulation at any time.

---

## Checking classifier calibration and deciding when to ask a human {#calibration-abstention}

Suppose a classifier returns `{"label":"allow","confidence":0.95}`. The field passes schema validation. What does 0.95 mean? Before you treat it as the probability of a correct decision, compare scores in that range with the fraction of correct decisions on a separate labeled dataset. This checks **calibration**. You could also derive a score from the logprobs of the labels. [Next-token probability](#20-token-probability-log-probability) tells you how likely a continuation is. To see how well the score predicts correctness, you need empirical evidence.

!!! use-cases "When this helps"
    - Measure how often the classifier is correct when it reports 95% confidence on a ticket.
    - Choose a threshold for escalating tickets and estimate the human review workload.

The table shows the conditional results of the classification of 100 requests. The requests are grouped according to the value of `confidence` returned by the model. Based on this information, we will determine the threshold of confidence at which the application will automatically accept a response.

| Score | Requests | Correct labels | Observed accuracy |
| ---: | ---: | ---: | ---: |
| 0.60 | 30 | 18 | 60% |
| 0.85 | 40 | 32 | 80% |
| 0.95 | 30 | 28 | 93.3% |

The application assigns a label automatically if the score reaches the threshold. Below that threshold, it leaves the decision to a human reviewer (*abstention*). **Coverage** is the fraction of all requests handled automatically. **Risk** is the fraction of those automatic decisions that are wrong.

To see where the first row of the next table comes from, set the threshold to 0.85. Both groups now qualify for automatic decisions. The group with a score of 0.85 has `40 − 32 = 8` errors. The group with a score of 0.95 has `30 − 28 = 2`. The system handles 70 of the 100 requests automatically. To estimate risk, divide the number of errors by those 70 automatic decisions.

| Threshold | Coverage | Errors among accepted cases | Sent for review |
| ---: | ---: | ---: | ---: |
| 0.85 | 70/100 = 70% | 10/70 ≈ 14.3% | 30 |
| 0.95 | 30/100 = 30% | 2/30 ≈ 6.7% | 70 |

If false positives are particularly expensive, consider counting such errors separately among automatic errors. Determine a threshold, taking into account the acceptable risk and how many requests a person can handle before making a mistake. Set this threshold and confirm the result using a delayed test. In a small group, even one error can significantly affect the results (for example, by 5 percentage points in a group of 20 requests). After changing the model or the audience, you need to measure the calibration again. [Calibration of probabilities](https://proceedings.mlr.press/v70/guo17a.html), [Selective responses when changing domains](https://aclanthology.org/2020.acl-main.503/)

!!! analogy "Everyday analogy"
    **Choosing when to paint a fence.** The forecast gives a 90% chance of dry weather. To see what that prediction is worth, look at 100 days with the same forecast. How many actually stayed dry? If you only paint when the chance of dry weather is very high, you’ll postpone the job more often. The fraction of days you go ahead corresponds to coverage. The fraction of those painting days when rain ruins your work corresponds to risk.

---
