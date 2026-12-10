# A classification prompt template {#11_1}

The service has three possible decisions. A known violation is enough to reject a record. If there is no known violation but a required feature is missing, send the record for review. Approval requires all mandatory features to be known and all rules to pass.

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

Here the answer is `{"can_be_used":false}`. An unknown violence field cannot undo an already established reason for rejection. The application routes `null` to a human reviewer. Agree on these meanings with whoever consumes the result.

| Change to the record above | Expected `can_be_used` | Reason |
| --- | --- | --- |
| Change only to `Famous person: NO` | `null` | `Violence` is still unknown. |
| Also remove the `Violence` line | `null` | An absent required field also calls for review. |
| Instead of removing it, set `Violence: NO` | `true` | All five required features are known and pass. `Face visible` may be absent. |

The schema below constrains the response format. A separate automated check compares the actual value with the expectation for each row.

```json
{"type":"object","properties":{"can_be_used":{"type":["boolean","null"]}},"required":["can_be_used"],"additionalProperties":false}
```

The [experiment with fully labeled records](#103-classification-gbnf-json-schema) needed only two values. Here the application needs a third state.

!!! analogy "Everyday analogy"
    A parcel labeled as containing prohibited goods is rejected even if nobody recorded its weight. If the contents are permitted but the required weight is missing, weigh it first. An empty field for an optional gift card does not hold up shipping.

## Adapting the template {#10_1}

<span id="102"></span><span id="104"></span>**Preserve meaning when extracting fields.** Use `UNKNOWN` when information is missing. `NO` means the feature was checked and found to be absent.

<span id="103-override-"></span><span id="105"></span>**Resolve conflicts between rules.** Specify which feature alone is sufficient for rejection. Test a record where every other field favors approval.

<span id="101"></span><span id="106"></span>**Change one thing at a time.** In the first comparison, move the entire data block. Test moving a single field within it in a separate comparison.

<span id="107-chain-of-thought"></span>**Keep evidence you can verify.** If the application needs a reason, ask for the rule name or a quotation from the input record. Check the quotation against the source.
