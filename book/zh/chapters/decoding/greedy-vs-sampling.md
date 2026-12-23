# 3. llama.cpp 中的贪心解码与随机采样 {#3-greedy-vs-sampling}

## 如何启用贪心解码 {#greedy}

在 llama.cpp 的标准采样链中，设置 `temperature = 0` 就会采用贪心解码。解码器从**到达温度处理这一步的候选项中**选取得分最高的词元。

!!! distinction "容易混淆的概念"
    - **`top_k = 1`** 在 Top-K 阶段就只保留一个候选。
    - **`temperature = 0`** 在温度阶段选取得分最高者。若 Top-K 与温度之间执行典型采样或 XTC，且仍有多个候选，原先的第一名可能已被过滤掉。参见 §9.1。

在常规采样链中，若其他参数取默认值且最高分唯一，两种方法结果相同。

!!! analogy "生活中的类比"
    每个路口的导航员都会选择最短的后续路径。这一系列决策可能会导致较长的绕行路线。因此，当前步骤中最佳的词元并不能保证整体上的成功结果。

### 何时适合使用贪心解码 {#_6}

- 这种贪心选择方式可以作为比较两个提示词的基本模式。
- 如果分数固定，贪心选择之前的每一步都按确定的规则执行，而且最高分候选项只有一个，结果就与随机数生成器的种子（`seed`）无关。

### 贪心解码的局限 {#_7}

- 贪心解码可能重复不恰当的短语，也可能选错标签。
- 如果同一请求在贪心解码下得到不同回答，请找出词元首次出现分歧的位置。比较两次运行所用的程序版本和该位置的词元分数。是否有两个候选词元并列最高分？
- 在[GBNF](#4-grammar-gbnf)中，选择受到语法规则的限制。例如，如果语法规则允许使用两个标签，需要检查原始数据，以确定模型是否选择了正确的标签。

### 随机种子如何影响结果的可复现性 {#seed}

| 参数 | 类型 | 默认值 |
| --- | --- | --- |
| `seed` | int | -1（随机值） |

`seed` 为采样用的伪随机数生成器设定初始状态。要复现实验，请同时记录模型、对话模板、llama.cpp 构建版本、硬件和批处理参数。单纯的 argmax 不涉及随机采样。

!!! analogy "生活中的类比"
    假设有个发牌程序。每次都从同样的一副牌、同样的初始顺序出发，用同一个算法洗牌，随机种子设为 42，就能重现同一次发牌结果。换一个程序，光知道种子是 42，就推不出发牌顺序。要复现实验，得把种子和运行条件一起记下来。

**如何验证固定 `seed` 时能否复现结果。** 准备好 `A-YES.json`，按照[照片审核实验](#prompt-order-reproduction)的步骤在 CPU 上启动服务器，在启动命令中加上 `--ubatch-size 64`。这个参数限制每个物理微批次的词元数。每次只处理一个请求。把下面的代码保存为 `seed_probe.py`，与 `A-YES.json` 放在同一目录。脚本会移除 JSON 模式约束，让模型自由生成文本，并连续两次发送同一请求。

```python
import json
from pathlib import Path
from urllib.request import Request, urlopen

body = json.loads(Path("A-YES.json").read_text(encoding="utf-8"))
del body["json_schema"]
body.update(seed=42, temperature=0.8, top_k=40, n_predict=16,
            cache_prompt=False, n_probs=10, post_sampling_probs=False)
for run in (1, 2):
    request = Request("http://127.0.0.1:8080/completion",
                      data=json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=120) as response:
        result = json.load(response)
    steps = result["completion_probabilities"]
    print(run, result["stop_type"], [step["id"] for step in steps])
    for step in steps:
        print(step["id"], [(t["id"], round(t["logprob"], 3))
                           for t in step["top_logprobs"]])
```

在脚本目录执行 `python3 seed_probe.py > run64.txt`。停止服务器，只把 `--ubatch-size 64` 改成 `--ubatch-size 128`，再启动服务器。执行 `python3 seed_probe.py > run128.txt`。先在每个文件内比较两次运行的词元 ID 列表，再比较两个文件中第一次运行的列表。

!!! misconception "常见误解"
    “不同服务器只要 `seed` 相同就一定返回相同文本。”

    即使 `seed` 相同，微批次大小、`llama.cpp` 构建版本和硬件也可能影响词元分数。ID 列表相同只能说明在本次测试条件下结果可复现。如果 ID 不同，找出首个分歧位置，比较候选词元及其[对数概率](#7_1)。如果一个列表恰好是另一个列表的前缀，请比较长度和停止原因（`stop_type`）。

---
