# 4. Constraining the response format with a GBNF grammar {#4-grammar-gbnf}

## 4.1 How a grammar restricts the choice of the next token {#41-grammar}

GBNF describes which strings are valid. The decoder keeps track of how much of the grammar the generated prefix has matched, including any nested structures. It allows a candidate only if its text fits that state. A complete response must follow the grammar, but an interrupted request may leave the client with only a prefix.

!!! analogy "Everyday analogy"
    Suppose a flight number must consist of two letters followed by three digits. After `AB`, the string `12` is a valid continuation, but `1X` breaks the format. The complete number `AB123` is well formed. You still need to consult the timetable to see whether the flight runs today.

## 4.2 Specifying the response structure with JSON Schema {#42-json-schema}

The way in which the response scheme is transmitted depends on which API endpoint of the llama.cpp server your application uses.

- For `/completion`, pass in `json_schema` or `grammar`. [Two complete requests](#103-classification-gbnf-json-schema) are described in §10.
- For `/v1/chat/completions`, place the `response_format` field from the example below at the same level as `messages` in the request body.

llama.cpp converts the supported portion of JSON Schema into a grammar. However, some limitations may be lost in this process. Verify that the resulting object is valid using the validation tools provided by your schema. [Support for JSON Schema in llama.cpp](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/grammars/README.md#json-schemas--gbnf)

!!! misconception "Common misconception"
    “Passing JSON Schema validation means the classification is correct.”

    Suppose the schema permits `positive`, `negative` and `neutral`. For “It was broken, so I returned it immediately”, `positive` passes the allowed-value check. Compare the label with the review to catch the error.

For this example, consider a separate classification task with three possible sentiment labels (`positive`, `negative` and `neutral`) and a required numeric field called `confidence`. The five-label task in Part 1, which includes `mixed`, needs its own schema.

```json
{
  "response_format": {
    "type": "json_schema",
    "json_schema": {
      "name": "classification",
      "strict": true,
      "schema": {
        "type": "object",
        "properties": {
          "label": { "type": "string", "enum": ["positive", "negative", "neutral"] },
          "confidence": { "type": "number" }
        },
        "required": ["label", "confidence"],
        "additionalProperties": false
      }
    }
  }
}
```

Will `{"label":"positive","confidence":2}` pass validation against the schema with a numeric `confidence` field? Yes. The schema requires `confidence`, and the type `number` allows 2. A field name alone imposes no range. If the application expects a value between 0 and 1, set those bounds in the schema and enforce them when you receive the response. You still need to measure how well scores within that range predict correct labels.

## 4.3 Combining GBNF with greedy decoding {#43-greedy}

GBNF grammar can limit the permissible continuations, both in a greedy selection mode and in a random selection mode. The first mode selects a leader among the remaining permissible candidates. The second mode allows for the selection of different continuations, if filters are applied to them.

### What if the grammar rules out the most likely token? {#_8}

Imagine that after `{"answer":` the candidate `maybe` receives the highest score. This field should be a boolean value. For a grammar mask, `maybe` is excluded from the selection process. If a candidate has been tested before the mask, then llama.cpp will repeat the selection process with the mask. Neither of these approaches requires a positive temperature value. [Order of candidate evaluation](#11)

### Validating JSON after generation {#_9}

First, analyze the model’s response as JSON. Then check the types of fields and the constraints of the schema. Finally, compare the values of the fields with the original data and the rules of the task. For example, if a product cannot be published according to its description, then the response `{"can_be_used":true}` will still pass the schema check, as there is only one required boolean field: `can_be_used`.

## 4.4 Debugging a GBNF grammar {#44-grammar}

1. When a JSON is interrupted, check the reason for the interruption, `n_predict`, the available context, and the `stop` strings. Make sure that the application has collected all the parts of the streamed response.
2. If the response is complete, but the fields do not meet expectations, check the API address and the parameter names (`json_schema` for `/completion`, `response_format` for `/v1/chat/completions`). Also, ensure that the JSON Schema keywords are properly supported.
3. If, during a separate check, the grammar rejects a valid line, leave aside one suspicious rule. For the rule “two letters and three digits”, verify that `AB123` is accepted, while `AB12` is rejected as an incomplete line. If both results are expected, return to the previous rule and repeat the check.
4. If the types are correct, but the values are incorrect, then check the prompt and the data in the examples with known answers. The “top-K” extension itself does not correct such errors.

---
