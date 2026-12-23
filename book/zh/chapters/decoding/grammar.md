# 4. 如何用 GBNF 语法约束回答格式 {#4-grammar-gbnf}

## 4.1 语法如何限制下一个词元的选择 {#41-grammar}

GBNF 描述了哪些字符串是有效的。解码器会记录生成的前缀与语法规则的匹配程度，包括任何嵌套结构。只有当候选字符串符合该状态时，才允许其继续处理。完整的响应必须遵循语法规则，而中断的请求则可能会让客户端只获得一个前缀。

!!! analogy "生活中的类比"
    假设航班号必须由两个字母和随后的三位数字组成。在 `AB` 之后接上 `12` 是合法的，但接 `1X` 就违反了格式要求。完整的航班号 `AB123` 格式正确。至于今天是否有这趟航班，还需要查时刻表。

## 4.2 如何用 JSON Schema 指定回答结构 {#42-json-schema}

响应方案传输的方式取决于你的应用程序所使用的 llama.cpp 服务器的哪个 API 端点。

- 调用 `/completion` 时，传入 `json_schema` 或 `grammar`。第 10 节给出了[两份完整的请求示例](#103-classification-gbnf-json-schema)。
- 对于 `/v1/chat/completions`，请将示例中的 `response_format` 字段放置在请求体的 `messages` 字段相同的层级位置。

llama.cpp 能够将 JSON Schema 中的有效部分转换为语法结构。不过，在这个过程中可能会有一些限制被忽略。请使用 JSON Schema 提供的验证工具来确认生成的结果是否有效。[llama.cpp 对 JSON Schema 的支持](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/grammars/README.md#json-schemas--gbnf)

!!! misconception "常见误解"
    “通过 JSON Schema 校验就说明分类正确。”

    假设模式允许 `positive`、`negative` 和 `neutral`。对“商品坏了，马上就退了”这条评论，`positive` 也能通过枚举值校验。要看出错误，必须对照评论内容核实标签。

这里另举一个分类任务的例子。它只有三个可选的情感标签（`positive`、`negative` 和 `neutral`），还要求填写数值字段 `confidence`。第一部分的分类任务有五个标签，其中包括 `mixed`，需要另写一份模式定义。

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

如果模式只要求 `confidence` 字段是数值，`{"label":"positive","confidence":2}` 能通过验证吗？可以。模式要求提供 `confidence` 字段，而 `number` 类型允许值为 2。字段名称本身不会限制取值范围。如果应用要求值介于 0 和 1 之间，就要在模式中写明上下限，收到回答后也要验证。即使数值都在这个范围内，仍需实际测量它们能否可靠地反映标签正确的可能性。

## 4.3 如何结合使用 GBNF 与贪心解码 {#43-greedy}

GBNF 语法在贪心解码和随机采样时都能限制允许生成的词元。贪心解码从符合语法的词元中选得分最高的一个。随机采样则按过滤后的概率分布选择，因此可能得到不同的合法续写。

### 如果语法排除了概率最高的词元会怎样？ {#_8}

假设在 `{"answer":` 后面，得分最高的候选项是 `maybe`，而该字段必须是布尔值。如果选择前先应用语法掩码，`maybe` 就会被排除。如果 llama.cpp 先尝试这个候选项，发现不合法后就会应用掩码并重新选择。两种方式在温度为零时都可以工作。[候选项的评估顺序](#11)

### 生成后如何验证 JSON {#_9}

首先，将模型的响应以 JSON 格式分析。然后检查字段的类型以及模式的约束条件。最后，将字段的值与原始数据和任务规则比较。例如，如果某个产品根据其描述无法被发布，响应 `{"can_be_used":true}` 仍然会通过模式检查，因为只有一个必填的布尔字段：`can_be_used`。

## 4.4 如何调试 GBNF 语法 {#44-grammar}

1. 当 JSON 数据出现中断时，检查导致中断的原因、`n_predict`、可用的上下文以及 `stop` 字符串。确保应用程序已经收集了传输响应的所有部分。
2. 如果响应是完整的，但字段不符合预期，请检查 API 地址和参数名称（`json_schema` 用于 `/completion`，`response_format` 用于 `/v1/chat/completions`）。此外，请确保 JSON Schema 关键词得到了正确的支持。
3. 如果在单独的检查过程中，语法规则拒绝了一个有效的行，可以忽略一条可疑的规则。对于“两个字母和三个数字”的规则，需要验证 `AB123` 是被接受的，而 `AB12` 则被拒绝，因为它是一个不完整的行。如果两种结果都是预期中的，回到之前的规则，继续检查。
4. 如果类型是正确的，但数值是错误的，需要检查提示词以及示例中的数据，这些数据的答案都是已知的。“top-K”扩展功能本身并不能纠正这样的错误。

---
