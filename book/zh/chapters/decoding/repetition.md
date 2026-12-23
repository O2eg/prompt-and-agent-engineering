# 5. 如何控制模型回答中的重复 {#5}

重复惩罚（`repeat_penalty`、`presence_penalty` 和 `frequency_penalty`）取决于最近出现过的词元。如果惩罚在解码器选出最高分候选项之前改变了排名，即使使用贪心解码，结果也可能改变。

!!! use-cases "什么时候用得上"
    - 测试能否减少长回答中同一段落的重复次数。
    - 排查加重惩罚后模型再次引用变量时为何会改名。

## 5.1 如何惩罚重复出现的词元（重复惩罚） {#51-repeat-penalty}

**练习准备。** 下面是计算过程的一个片段。要在 Python 3 中运行，先在片段前加上 `token, recent_tokens, logit, penalty = 7, [7, 9], -3, 1.2`，在片段末尾加上 `print(logit)`。然后把列表中的 7 换成 8，看看惩罚是否还会生效。

| 参数 | 类型 | 默认值（不施加惩罚） |
| --- | --- | --- |
| `repeat_penalty` | float | 1.0 |

如果词元在回看窗口中出现过，就按 logit 的正负分别处理。正值除以 `repeat_penalty`，负值乘以同一个系数。当系数大于 1 时，这两种运算都会降低得分。

```python
if token in recent_tokens:
    logit = logit / penalty if logit > 0 else logit * penalty
```

例如，当系数为 1.2 时，3 的 logit 值为 2.5，而-3 的 logit 值为-3.6。如果另一个候选词元的 logit 值为 2.8，即使 top_k 为 1，惩罚因素仍然可以改变获胜者。[惩罚机制的实现](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/src/llama-sampler.cpp)

以下范围仅作为初次尝试的参考指南。这种效果的有效性取决于特定模型的 logit 值，以及需要从模型继续生成的文本。

| repeat_penalty (p) | 预期效果 |
| --- | --- |
| 1.0 | 已禁用 |
| 1.0 &lt; p ≤ 1.1 | 轻度抑制重复 |
| 1.1 &lt; p ≤ 1.3 | 更强地抑制重复 |
| p &gt; 1.3 | 惩罚过强可能损害输出质量 |

> 生成结构化内容时，可以从 `repeat_penalty = 1.0` 开始试。重复惩罚按词元 ID 生效。在 JSON 中，单独的冒号与引号和冒号组成的词元可能有不同的 ID。惩罚过强时，模型可能难以在多个对象中重复输出同一个必填键。

---

## 5.2 检查最近多少个词元是否重复（repeat last N） {#52-repeat-last-n}

| 参数 | 类型 | 默认值 |
| --- | --- | --- |
| `repeat_last_n` | int | 64 |

参数 `repeat_last_n` 决定了在计算重复行为的惩罚时，应考虑文本中最后多少个词元。

当 `repeat_last_n = 64` 时，历史记录中包含最多 64 个最后的词元。一个单词可以占据这个窗口内的多个位置。

| repeat_last_n | 效果 |
| --- | --- |
| 0 | 已禁用 |
| 64 | 默认窗口 |
| 256+ | 宽大的窗口能够有效避免在大尺度下的重复现象。 |
| −1 | 使用当前可用的上下文大小 |

---

## 5.3 如何惩罚已出现过的词元（存在惩罚） {#53-presence-penalty}

| 参数 | 类型 | 示例值 |
| --- | --- | --- |
| `presence_penalty` | float | −0.5, 0, 0.5 |

只要词元在历史窗口中出现过，解码器就从它的 logit 中减去 `presence_penalty`，且**只减一次**。取正值会降低得分，取负值会提高得分，设为零则关闭这项惩罚。[llama.cpp 版本 `7de1119` 的命令行接口（CLI）](https://github.com/ggml-org/llama.cpp/blob/7de1119facdc7d8184594929e9182774beaf16c4/common/arg.cpp#L2096-L2115)会检查 `presence_penalty` 和 `frequency_penalty` 是否为有限数。API 还可能另有取值限制。

```
logit[token] -= presence_penalty   （前提是该词元至少出现过一次）
```

---

## 5.4 如何按词元出现的频次施加惩罚（频率惩罚） {#54-frequency-penalty}

| 参数 | 类型 | 示例值 |
| --- | --- | --- |
| `frequency_penalty` | float | −0.5, 0, 0.5 |

在 `frequency_penalty` 中，解码器会减去一个与窗口内出现次数**成比例的量**。假设某个词元出现了三次，其 logit 值为 4。如果系数为 0.5，则计算结果为 `4 − 3 × 0.5 = 2.5`。如果系数为 -0.5，则结果为 `4 − 3 × (−0.5) = 5.5`，这鼓励了重复的出现。

```
logit[token] -= frequency_penalty * count(token)
```

!!! analogy "生活中的类比"
    假设复印店每印一份收 2 卢布。同一页印一份要 2 卢布，印三份要 6 卢布。频率惩罚为正时也是这样，词元每出现一次，就多扣固定的分数。相比之下，存在惩罚就像每一页只收第一份的钱。

### 比较重复惩罚、存在惩罚和频率惩罚 {#repeat-presence-frequency-penalty}

| 属性 | [repeat_penalty](#51-repeat-penalty){.term-link} | [presence_penalty](#53-presence-penalty){.term-link} | frequency_penalty |
| --- | --- | --- | --- |
| 怎样调整 logit | 按正负号决定缩放方式 | 词元出现过就扣一次固定分值 | 扣除惩罚系数与出现次数的乘积 |
| 是否取决于出现次数？ | 否 | 否 | 是 |
| 以点菜为例 | 点过的菜吸引力降低了 | 只看这道菜是否标记为“点过” | 这道菜之前每点过一次，就多加一笔费用 |

在为重复行为选择惩罚措施时，首先设定中立的惩罚值（`repeat_penalty = 1`，`presence_penalty = 0`，`frequency_penalty = 0`）。需要分别调整每个系数的值。如果同时应用多种惩罚措施，这些惩罚的效果需要相加计算，同时要考虑它们被应用的顺序。

---
