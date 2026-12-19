# 分类任务的提示词模板 {#11_1}

在提示词 `A` 到 `D` 的实验中，能否发布一张照片只取决于一个事实：照片里有没有公众人物。每张照片的 `Famous person` 属性都有确定的值。现在服务要检查五个属性。部分字段可能缺失，有些字段的值可能是 `UNKNOWN`，而非 `YES` 或 `NO`。服务需要区分三种结果。

1. 如果任何已知的属性表明该内容不适合发表，则返回 `false`。其余字段无法改变这一决定。
2. 如果不存在已知的违规行为，但某个必需的属性尚不清楚，应返回 `null`。应用会将照片以及所有可用的信息发送给管理员进行审核。
3. 如果所有必需的属性都已确定，并且没有任何因素阻碍文章的发表，则返回 `true`。

在尝试使用模板之前，请先更新响应模式。在[双输入示例](#103-classification-gbnf-json-schema)中，`can_be_used` 的类型为 `boolean`。这样的模式可以排除 `null` 的情况，即使指令需要人工审核也是如此。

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

预期的响应是 `{"can_be_used":false}`。根据这项政策，`Famous person: YES` 单独就能阻止发布。关于 `Violence` 的缺失信息无法改变这一决定。

表中每一行只改变照片描述中的 `Famous person` 和 `Violence`。固定 `Real photo` 为 YES，`Nudity` 和 `Hate symbols` 均为 NO。表格把预期判断与单独运行 [Qwen3.5-4B Q6_K](#prompt-order-reproduction) 得到的回答作了对比。我们把上面的文本块发往 `/completion`，末尾不加换行符，使用对照实验的设置和下方的模式定义。

| 公众人物 | 暴力 | 按规则应得的结果 | Qwen 的回答 |
| --- | --- | --- | --- |
| YES | UNKNOWN | `false` | `false` |
| NO | UNKNOWN | `null` | `null` |
| NO | 字段被省略了 | `null` | **`true`** |
| NO | NO | `true` | `true` |

在第三次实验中，我们从照片描述中删去了 `Violence` 字段。服务器返回的 JSON 格式正确，模型却允许发布。缺少这一字段时，无法确定是否有人检查过照片中的暴力内容。按规则，应该转交人工审核（`null`）。只有第四行明确写着 `Violence: NO`。对照参考答案时，既要检查 `can_be_used` 的类型，也要检查它的值。

```json
{"type":"object","properties":{"can_be_used":{"type":["boolean","null"]}},"required":["can_be_used"],"additionalProperties":false}
```

新的规范要求每个响应中都必须包含 `can_be_used` 字段。如果需要提交一个案例供人工审核，返回的响应应该严格为 `{"can_be_used":null}`。空对象 `{}` 以及用字符串 `"null"` 代替空值都会导致验证失败。关于如何处理这三种可能的值，我们已经与接收响应的团队达成了共识。

**一旦获得了这些属性信息**，就可以在不运行模型的情况下通过代码来检查决策结果。该函数首先会查找任何可能导致发表受阻的原因，然后检查数据是否完整。如果反过来操作，就会错误地将表格中的第一个案例发送给人工审核。

**对于这个练习。** 将函数保存在 `policy.py` 文件中。从同一个目录运行 `python3 -c "from policy import decide; print(decide({}), decide({'Famous person': 'YES'}))"`。预期输出为 `None False`。这个程序通过两个 Python 字典来本地检查规则。你不需要服务器来运行这个程序。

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

当你将结果序列化为 JSON 格式时，Python 中的 `None` 会变成 `null`。请分别评估属性提取的准确率。

!!! analogy "生活中的类比"
    假设一个包裹的标签上标注了禁止携带的物品。即使没有人记录该包裹的重量，工作人员仍然会拒绝接收该包裹。如果包裹的内容是被允许的，但缺少所需的重量信息，工作人员会先对包裹进行称重。不过，如果省略了可选的礼物信息的话，也不会影响包裹的运输。

## 如何根据自己的分类规则修改模板 {#10_1}

<span id="102"></span><span id="104"></span>**提取字段时要保留原意。** 如果缺少信息，就填写 `UNKNOWN`。只有核实过、确认该特征不存在时，才能填 `NO`。

<span id="103-override-"></span><span id="105"></span>**明确哪些属性会阻止发布。** 逐一单独测试。例如，设置 `Famous person: YES`，其他字段都取允许发布的值。预期结果仍然是禁止发布（`false`）。

<span id="101"></span><span id="106"></span>**逐一检查每个更改。**在第一次比较时，移动整个数据块。如果你想检查该数据块中单个字段的位置，请通过单独的比较来实现。

<span id="107-chain-of-thought"></span>**明确如何核实模型的判断依据。** 如果需要解释，可以让模型指出禁止发布的规则，或引用照片描述中的原文（例如 `Famous person: YES`）。再对照实际发送给模型的文本核实引用。上面的模式只允许 `can_be_used` 这一个字段。要增加 `rule` 或 `evidence`，就得扩展模式并更新验证程序，也可以另发一次请求单独获取解释。
