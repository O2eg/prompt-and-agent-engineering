# 4. Grammar (GBNF) {#4-grammar-gbnf}

## 4.1 What a grammar does {#41-grammar}

GBNF describes valid strings. The decoder tracks the parse state of the generated prefix, including nested structures. It admits a token only if its text is compatible with that state. An output completed according to the grammar follows its syntax. An external stop can leave the client with only a prefix.

!!! analogy "Everyday analogy"
    Imagine filling out a form that enables only the keys valid at the current position. Where a digit is required, the keys for letters are disabled. Elsewhere only a closing bracket may be legal. A grammar constrains each next choice in much the same way.

## 4.2 JSON Schema and structured output {#42-json-schema}

The native `/completion` endpoint accepts `json_schema` or `grammar`. For `/v1/chat/completions`, the example below shows a `response_format` fragment to include alongside `messages`. llama.cpp converts a supported subset of JSON Schema into a grammar. Conversion may skip unsupported constraints. Validate the completed object separately with a full validator for your schema. [JSON Schema support in llama.cpp](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/grammars/README.md#json-schemas--gbnf)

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

!!! analogy "Everyday analogy"
    If [GBNF](#4-grammar-gbnf){.term-link} is a form you draw with a ruler, JSON Schema is a template you order by describing its fields: a string for a name, a number for age, or one of three allowed choices. The form is generated for you. In our schema, `confidence` must be a number. [Confidence calibration](#calibration-abstention) still requires labeled examples.

## 4.3 Compatibility with greedy decoding {#43-greedy}

Both greedy decoding and random sampling work with an active grammar. Greedy selects a leader among the remaining valid candidates. Sampling can choose different continuations if the filters leave several.

### What if the leading token is invalid? {#_8}

Suppose `maybe` has the highest score after `{"answer":`, but the field must be Boolean. A grammar mask removes `maybe`. If llama.cpp first tried a candidate without the mask, it retries with the mask after rejection. Neither path requires a positive temperature. [Candidate validation order](#11)

### What to check after generation {#_9}

Parse the text as JSON, then check types and schema constraints. Finally compare the values with the source. A wrong `true` in place of `false` can pass both formal checks.

## 4.4 Debugging grammar problems {#44-grammar}

1. For truncated JSON, inspect the stop reason, `n_predict`, available context, and `stop` strings. Confirm that the application collected every chunk of a streamed response.
2. If the answer completed but fields are unexpected, verify the endpoint, parameter name, and support for the JSON Schema keywords you used.
3. If the types are correct but a value is wrong, test the prompt and data on examples with known answers. Increasing top-K alone will not fix a classification error.

---
