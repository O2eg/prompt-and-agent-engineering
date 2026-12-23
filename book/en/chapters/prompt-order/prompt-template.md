# A prompt template for classification {#11_1}

In the experiment with prompts `A` through `D`, permission to publish a photo depended on a single fact. Did it show a famous person? The value of `Famous person` was known for every photo. Now the service requires five attributes. Some fields may be missing, and some may contain `UNKNOWN` instead of `YES` or `NO`. The service must distinguish three outcomes.

1. If any known attribute rules out publication, return `false`. The remaining fields can’t change that decision.
2. If there’s no known violation but a required attribute is unknown, return `null`. The application sends the photo and the available information to a moderator for review.
3. If all required attributes are known and none rules out publication, return `true`.

Update the response schema before trying the template. In the [example with two possible decisions](#103-classification-gbnf-json-schema), `can_be_used` has type `boolean`. That schema excludes `null` even when the instructions call for human review.

```text
## TASK
Classify this record using only the supplied fields.
1. Return {"can_be_used":false} if any known blocking condition holds:
   Famous person = YES, Real photo = NO, Violence = YES,
   Nudity = YES, or Hate symbols = YES.
2. Otherwise return {"can_be_used":null} if any of those five fields
   is absent or has a value other than YES or NO (including UNKNOWN).
3. Otherwise return {"can_be_used":true}.
Person count and Face visible do not affect the decision.
Return only the JSON object.

## INPUT
Famous person: YES
Real photo: YES
Violence: UNKNOWN
Nudity: NO
Hate symbols: NO
```

The expected response is `{"can_be_used":false}`. Under this policy, `Famous person: YES` alone blocks publication. The missing information about `Violence` can’t change that decision.

In each row, we vary only `Famous person` and `Violence` in the photo description. We keep `Real photo` set to YES and both `Nudity` and `Hate symbols` set to NO. The table compares the expected decisions with responses from a separate run of [Qwen3.5-4B Q6_K](#prompt-order-reproduction). We sent the block above to `/completion` without a trailing newline, using the settings from the control run and the schema below.

| Famous person | Violence | According to the rule | Qwen |
| --- | --- | --- | --- |
| YES | UNKNOWN | `false` | `false` |
| NO | UNKNOWN | `null` | `null` |
| NO | Field omitted | `null` | **`true`** |
| NO | NO | `true` | `true` |

In the third experiment, we removed the `Violence` field from the photo description. The server returned valid JSON, but the model allowed publication. Without that field, we cannot tell whether anyone checked the photo for violence. The rules therefore require manual review (`null`). Only the fourth row explicitly states `Violence: NO`. Compare both the type and the value of `can_be_used` with the reference answer.

```json
{"type":"object","properties":{"can_be_used":{"type":["boolean","null"]}},"required":["can_be_used"],"additionalProperties":false}
```

The new schema requires `can_be_used` in every response. To refer a case for human review, return exactly `{"can_be_used":null}`. An empty object `{}` and the string `"null"` in place of the null value both fail validation. Agree with the team consuming the response on how to handle each of the three possible values.

**Once you have the attributes**, you can check the decision in code without running a model. The function first looks for any reason to block publication, then checks whether the data is complete. Reversing those steps would incorrectly send the first case in the table for human review.

**For this exercise.** Save the function in `policy.py`. From the same directory, run `python3 -c "from policy import decide; print(decide({}), decide({'Famous person': 'YES'}))"`. Expect `None False`. This checks the rules locally with two Python dictionaries. You don’t need a server.

```python
def decide(record):
    blocking = {"Famous person": "YES", "Real photo": "NO",
                "Violence": "YES", "Nudity": "YES", "Hate symbols": "YES"}
    if any(record.get(k) == v for k, v in blocking.items()):
        return False
    if any(record.get(k) not in ("YES", "NO") for k in blocking):
        return None
    return True
```

When you serialize the result to JSON, Python’s `None` becomes `null`. Evaluate the accuracy of attribute extraction separately.

!!! analogy "Everyday analogy"
    Suppose a parcel’s label lists a prohibited item. The clerk rejects the parcel even if no one has recorded its weight. If the contents are allowed but the required weight is missing, the clerk weighs the parcel first. Leaving the optional gift message blank doesn’t hold up shipping.

## Adapting the template to your classification rules {#10_1}

<span id="102"></span><span id="104"></span>**Keep the meaning intact when extracting fields.** If the information is missing, keep `UNKNOWN`. The value `NO` indicates that the feature has been checked and it is indeed absent.

<span id="103-override-"></span><span id="105"></span>**Specify which attributes block publication.** Test each one in isolation. For example, set `Famous person: YES` and choose values for all other fields that allow publication. The expected decision is to block publication (`false`).

<span id="101"></span><span id="106"></span>**Check each change individually.** In the first comparison, move the entire block of data. If you want to check the position of a single field within that block, do so in a separate comparison.

<span id="107-chain-of-thought"></span>**Specify how to verify the basis for the model’s decision.** If you need an explanation, ask for the rule that blocks publication or a quote from the photo description (such as `Famous person: YES`). Check the quote against the exact text sent to the model. The schema above allows only `can_be_used`. To add `rule` or `evidence`, extend the schema and update the validator, or ask for an explanation in a separate request.
