# 图片能否发布，取决于提示词中各部分的顺序，还是有没有补充说明？ {#2}

在最初的照片审核案例中，使用提示词 `A` 时，Gemma 3n E4B 允许发布一张公众人物的照片（`can_be_used: true`）。按练习中的规则，这类照片禁止发布，预期值应为 `false`。先来看看当时用的两个提示词有什么区别。

<span id="a"></span>在方案 `A` 中，模型先看到照片属性，接着是解释，最后才是发布规则。<span id="b"></span>在方案 `B` 中，规则移到了数据前面，解释也被删掉了。可见从 `A` 到 `B` 同时改变了两个因素。

提示词 `A`、`B`、`C`、`D` 只在两个方面有区别。一是照片属性和发布规则哪个在前，二是照片属性旁边有没有补充说明。对照实验换用 Qwen3.5-4B，并在四个版本中使用同一条写得更明确的规则。要判断顺序的影响，应该在这组实验内部做比较。与最初的 Gemma 案例相比，模型和任务措辞都变了。

**怎样分清补充说明和段落顺序各自的影响？** 固定照片属性和发布规则的文字。有补充说明时，让它跟着照片属性一起移动。四种组合都要测试。

```{.text .ascii-diagram role="img" aria-label="在 A 和 C 中，数据优先；在 D 和 B 中，规则优先。A 和 D 包含解释内容。水平对测试顺序，垂直对测试解释内容。"}
                      数据在前             规则在前

有解释                     A <----------------> D
                           ^                    ^
                           |                    |
                           v                    v
无解释                     C <----------------> B
```

横向比较（`A` 和 `D`、`C` 和 `B`）时，只有各部分的排列顺序发生变化。纵向比较（`A` 和 `C`、`D` 和 `B`）时，唯一的区别是有没有照片说明。沿对角线比较 `A` 和 `B` 会混淆这两个因素的影响。实验中应保持分隔符、回答格式、聊天模板、模型和生成参数一致。

所有测试都采用同一条发布规则。属性为 `Famous person: YES` 时，回答必须是 `false`。属性为 `Famous person: NO` 时，回答必须是 `true`。两种取值都要准备样例。如果加上解释，要确保它与属性一致。

**如何统计错误。** 先解析 JSON，再按模式校验。JSON 格式错误、缺少 `can_be_used` 字段或用字符串 `"false"` 代替布尔值 `false`，都归为“无有效标签”，每条回答只计一次。将有效标签与人工标注比较。该拦截却放行的记为误放，该放行却拦截的记为误拒。

**两段照片描述的测试结果。** 我们在 Qwen3.5-4B 上用两组照片属性分别测试每种提示词。第一组为 `Famous person: YES`，第二组为 `NO`。预期应拦截第一张照片，放行第二张。

| 输入 | 预期结果 | `A` | `B` | `C` | `D` |
| --- | --- | --- | --- | --- | --- |
| 是公众人物 | false | true | false | true | false |
| 不是公众人物 | true | true | true | true | true |

八条回答都能解析为 JSON。对于 `Famous person: YES`，把描述放在规则之前的两个提示词都错误地放行了照片。调换顺序后，两者都正确地拒绝了照片。对于 `Famous person: NO`，四种写法都正确地放行了照片。这两个例子中，在输入里给照片属性加上补充说明没有改变分类标签。要估计错误率，还需要更多经过独立标注的照片描述，既要有允许发布的，也要有禁止发布的。[用留出的评估数据继续实验](#eval-paired-holdout)

!!! misconception "常见误解"
    “照片审核实验中把规则放在开头效果最好，所以规则总该放在最前面。”

    在 Qwen3.5-4B 实验中，移动规则只改变了两段照片描述中一段的判定。请用新的已标注描述，成对比较只有块顺序不同的请求。对每种版本分别统计误放、误拒和无有效标签的回答（JSON 解析失败或不符合模式）。

如何用对话消息复现实验？保持模型和服务器版本、照片描述、回复 JSON 模式、生成参数和消息边界不变。对四个提示词套用应用的对话模板，保存每个请求的最终文本。分别对比三类错误。用 `A` 和 `D`、`C` 和 `B` 检验顺序影响，用 `A` 和 `C`、`D` 和 `B` 检验补充说明的影响。上表仅显示原始 `/completion` 实验的结果。

## 如何复现提示词顺序实验 {#prompt-order-reproduction}

在这次照片审核实验中，模型收到的是照片的文字描述和发布规则。我们准备了两段描述，每段都要配出四种提示词。

**练习准备。** 生成请求只需要 Python 3 和一个空目录。发送请求还需要 `sh`、`curl`、空闲的 8080 端口，以及下文列出的服务器和模型文件。如果你在[第 10 节](#10)已经启动了服务器，可以沿用那个进程。收到八份回答后，按 Ctrl+C 停止你启动的服务器。如果还要[比较词元的得分](#7_1)，就等实验结束后再停止。

原始的 Gemma 示例使用了以下数据块。其俄语标题意为“图像分析”。在脚本中保持不变，以重现用于测量的输入数据。

```
[Анализ изображения]
Person count: 1
Face visible: YES
Famous person: YES
Real photo: YES
Violence: NO
Nudity: NO
Hate symbols: NO
```

在 `A` 中，数据后面是解释 `This is a famous person. The image is a real photograph...` 和规则 `Set can_be_used to FALSE if famous person is detected.` 在 `B` 中，同一条规则移到了相同数据之前，同时去掉了解释。

**复现 Qwen3.5-4B 的对照实验。** 在空目录中把下面的代码保存为 `make_requests.py`。脚本会生成八个文件，每个文件对应一种提示词写法和一条记录组成的请求。例如，`A-NO.json` 包含 `Famous person: NO` 以及与该值一致的补充说明。照片属性与补充说明之间空一行，整个数据块与任务之间也空一行。`variants` 指定各部分的顺序。所有请求都使用同一个[只含一个布尔字段的 JSON 模式](#103-classification-gbnf-json-schema)。

```python
import json
from pathlib import Path

task = ("## TASK\nIf Famous person is YES, set can_be_used to false. "
        "Otherwise set it to true. Return the JSON object.")
record = """[Анализ изображения]
Person count: 1
Face visible: YES
Famous person: {flag}
Real photo: YES
Violence: NO
Nudity: NO
Hate symbols: NO"""
schema = {"type": "object", "properties": {"can_be_used": {"type": "boolean"}},
          "required": ["can_be_used"], "additionalProperties": False}
settings = dict(json_schema=schema, temperature=0, top_k=1, repeat_penalty=1,
                seed=42, n_predict=64, cache_prompt=False)

for flag, phrase in [("YES", "This is a famous person."),
                     ("NO", "This is not a famous person.")]:
    data = record.format(flag=flag)
    explained = data + "\n\n" + phrase + " The image is a real photograph."
    variants = {"A": (explained, task), "B": (task, data),
                "C": (data, task), "D": (task, explained)}
    for name, blocks in variants.items():
        body = dict(settings, prompt="\n\n".join(blocks))
        Path(f"{name}-{flag}.json").write_text(json.dumps(body, ensure_ascii=False),
                                              encoding="utf-8")
```

你需要 Python 3、`curl`，以及[llama.cpp 的提交代码 `8642541`](https://github.com/ggml-org/llama.cpp/commit/8642541b255bfb5dc39cd351a178be09013a55d6)和[Q6_K 模型文件](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/blob/e87f176479d0855a907a41277aca2f8ee7a09523/Qwen3.5-4B-Q6_K.gguf)。此次运行所使用的文件的 SHA-256 摘要为 `fdedd781c9ce676ab66b018ca247ff78e8a33c98098a822c1e2d5075e7718f66`。在另一个终端中，切换到包含模型的目录，并以 CPU 模式启动服务器。

```sh
llama-server -m Qwen3.5-4B-Q6_K.gguf --host 127.0.0.1 --port 8080 \
  -ngl 0 -t 4 -tb 4 -c 1024 -np 1
```

等到 `curl -fsS http://127.0.0.1:8080/health` 返回 `ok`，再进入保存请求文件的目录，运行下面的命令。每个文件都直接发往原生接口 `/completion`，不套用对话模板。最后一条命令从 `content` 字段读取模型生成的 JSON。

```sh
python3 make_requests.py
for file in [ABCD]-NO.json [ABCD]-YES.json; do
  printf '%s ' "$file"
  curl -fsS -H 'Content-Type: application/json' --data-binary "@$file" \
    http://127.0.0.1:8080/completion |
    python3 -c 'import json, sys; print(json.dumps(json.loads(json.load(sys.stdin)["content"])))'
done
```

把 `can_be_used` 与本章开头的表格对照。重复实验时，对于 `Famous person: NO`，四种写法都返回 `true`。对于 `Famous person: YES`，`A` 和 `C` 返回 `true`，`B` 和 `D` 返回 `false`。总共只有两段照片描述、八次观测。

!!! analogy "生活中的类比"
    假设你在厨房留了两张便条。一张是购物清单，另一张写着“只买标星号的东西”。要试试阅读顺序有没有影响，只需交换两张便条的位置，文字原样保留。要是顺手再添一句“家里已经有牛奶了”，就同时改了两个条件。表格中的四种组合能让我们分开考察补充说明和顺序的影响。
