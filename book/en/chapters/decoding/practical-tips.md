# 13. Practical advice on tuning text generation {#13}

## 13.1 Choosing a baseline for an experiment {#131}

Start with the recommendations for your model. [Choose a baseline for your task](#12-summary) and save the settings. Change one parameter at a time and send the same requests on every run.

## 13.2 Finding the cause of an incorrect response {#132}

| Symptom | What to check first | How to test a possible cause |
| --- | --- | --- |
| A phrase or an entire paragraph repeats | Does the phrase appear repeatedly in the prompt or sample answers? Does the chat template match the model? | Compare the model’s responses before and after changing one penalty for repetitions. Check whether the necessary repetitions are still retained. |
| The text loses coherence | Template, input data, quantization, and sampling settings | First, obtain an answer using a short example with the recommended template. Then change the temperature. |
| Truncated JSON | The reasons for termination, the limit on the number of response tokens, and obtaining all parts of the stream | Save the model text before it is processed by the application, as well as the reason for the stoppage of the generation process. Check whether the entire text is interpreted as JSON. |
| The response field is empty | Does the field in the original document have any meaning? And does the schema allow for an empty string to be entered? | Provide two documents with one difference: for example, in the first document, there is an order number, while in the second document, this number is omitted. Compare the values of the fields in the responses. |
| The model appears to have forgotten a fact | Has the desired fragment been included in the request to the model after selecting the documents and trimming the text? | Move the same fact closer to the question, while keeping the limit intact. If it no longer exists at the input level, correct the build of the context. |
| The responses are identical | Greedy mode, fixed seed, number of acceptable candidates | Compare the allowed options and parameters for execution before making any changes to the model. |

## 13.3 Comparing generation settings on the same inputs {#133-ab}

1. Prepare the [set of tools for configuration and individual testing](#eval-paired-holdout). Include rare cases with high error rates (for example, reviews containing personal data, which cannot be published).
2. Compare configurations `A` and `B` on the same inputs, such as a set of reviews that moderators have already approved or rejected. Change one parameter, such as temperature. Keep the model version, inference runtime and all other settings fixed.
3. To evaluate the variability in a random sampling, use the same set of `seed` for both configurations in every request. For example, 40 independently selected reviews and three values of `seed` will result in 120 runs for each configuration. The number of different reviews remains the same, which is 40.
4. For each request, compare the answers under settings `A` and `B` for correctness, format and length. Repeat individual requests to measure variation across runs. Then evaluate your chosen settings on held-out requests you didn’t use for tuning.

---
