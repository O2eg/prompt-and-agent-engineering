# 如何从用户的角度进行验收测试 {#agent-acceptance}

!!! principle "工程原则"
    假设所有测试都通过了。用户能否真正完成任务？**请尝试在用户的权限下，通过相同的界面测试，比如搜索表单或命令行。事先确定用户应该看到什么内容。**直接调用内部函数可能会忽略输入处理、记录选择或显示方面的错误。

**对于这个练习。** 将 `orders.py` 和 [test_orders.py](#agent-script-parity) 复制到单独的文件夹中。首先运行 `python3 -m unittest -v test_orders`。如果四个测试都通过，就可以继续修改代码了。要修改代码，可以将带有 `-` 和 `+` 符号的行替换为原来的行。在本章的末尾，请确保实现了正确的功能，并保存了所有五个测试。

让我们回到寻找订单的教育任务上。智能体报告称，已经通过了四项自动化测试。支持团队询问是否可以发布修复方案。买家名为 A-17，操作员选择了 Passage。你即将发布的版本，操作员会看到什么状态？

## 操作员查询订单后应看到什么 {#agent-order-criteria}

在教程中使用的示例中，操作员通过命令行来搜索订单。以修正后的[program orders.py](#agent-order-example)为例。操作员已经选择了其中一个可用的商店。为了接受这些订单，需要提前写下对订单记录的预期响应。现在，执行包含 `orders.py` 的文件夹中的命令，并将实际结果与代码的每一行进行对比。

| 命令 | 显示给操作员的消息 | 退出码 |
| --- | --- | ---: |
| `python3 orders.py --store depot --number ' a-17 '` | 待自提 | 0 |
| `python3 orders.py --store passage --number A-17` | 已发货 | 0 |
| `python3 orders.py --store depot --number b-04` | 打包中 | 0 |
| `python3 orders.py --store passage --number B-04` | 未找到订单 | 1 |

最后两行要放在一起看。倒数第二行确认 B-04 在 Depot 确实存在，而且记录中订单号两端的空格没有妨碍匹配。这样，在 Passage 查询时得到“未找到订单”，才能检验查询是否区分门店。如果两家门店都没有 B-04，同样的结果就很难说明门店过滤条件是否生效。

!!! result-check "如何验证结果"
    在两家门店都查看 B-04。将消息和退出代码与表格比较。该订单在 Passage 门店中缺失，因此那里的退出代码为 1 表示检查通过。

## 如何记录订单查询功能正常工作的证据 {#agent-acceptance-evidence}

在本地验证订单查询时，记录实际测试的代码版本和未提交的改动。在共享的预发布环境中，要[把测试请求和实际处理它的服务版本关联起来](#agent-stage-delivery)。否则，通过验收的可能是上一个版本。

!!! principle "工程原则"
    查询可能返回正确的答案，却同时改动了另一笔订单的状态。**调用查询函数前，先独立复制一份订单列表，调用后再逐项比较整个列表。** 只核对订单总数发现不了某一条记录的状态变化。

把验收记录保存为 Markdown 文件，例如 `md_protocols/20261210T111000Z-order-status-acceptance.md`。对每条命令，记下程序版本、输入、预期输出、实际输出和退出码。你也可以[把这四个场景写成自动化测试](#agent-script-parity)。[需求规格说明](#agent-spec-example)还要求查询状态时不能修改任何订单记录。程序完全可能在输出正确结果的同时改动另一张订单。在这个原型中，每次启动程序都会重新创建订单列表。

将这段脚本保存在与 `orders.py` 相同的目录下，命名为 `check_readonly.py`。然后运行 `python3 check_readonly.py`。该脚本会调用 `find_status` 函数，并将 `ORDERS` 列表与其原始副本比较，整个过程在单个 Python 进程中完成。这样，我们可以在程序终止之前检测到内存中的变化。

```python
from copy import deepcopy
from orders import ORDERS, find_status

before = deepcopy(ORDERS)
for store, number, expected in [
    ("passage", "A-17", "已发货"),
    ("passage", "B-04", None),
]:
    actual = find_status(ORDERS, store, number)
    if actual != expected:
        raise AssertionError((store, number, expected, actual))
    if ORDERS != before:
        raise AssertionError("查询期间订单记录发生变化")
print("Order records unchanged after a hit and a miss")
```

再次运行检查命令：`python3 -O check_readonly.py`。在优化模式下，[Python 会移除 `assert` 语句](https://docs.python.org/3/using/cmdline.html#cmdoption-O)，包括其中的任何调用。这里的查找操作是在单独的行上进行的。`if` 语句用于检查结果，并验证在两种模式下记录都是完整的。

四次运行 `orders.py` 验证了查询命令的结果。在 `check_readonly.py` 中两次调用 `find_status`，确认订单列表没有变化。如果交付内容还包括网页表单，请用操作员账号登录测试环境，打开表单，选择“Passage”，输入“A-17”，核对门店代码并**在屏幕上**查看状态。本地原型只包含查询函数和命令行界面。表单功能和用户权限需要另行设计测试场景来验证。

!!! result-check "如何验证结果"
    在 `check_readonly.py` 的副本中，插入 `ORDERS[0] = ("depot", "A-17", "Canceled")`，放在 `if ORDERS != before:` 正上方，保持相同的缩进。每条订单记录都是一个元组，要改变其中一个字段，就要替换整个元组。记录总数仍然不变。

    运行 `python3 check_readonly.py`。我们在 Passage 中搜索订单，并更改了它们在 Depot 中的状态。搜索结果保持不变，但在比较整个列表时，应该会显示“搜索后订单的状态已发生变化”。删除占位符，并确保再次执行检查。

## 验收测试能否发现订单查询中的缺陷？ {#agent-independent-verification}

!!! principle "工程原则"
    如果测试使用与检查时相同的搜索函数来计算订单的预期状态，可能会返回错误的答案作为正确的结果。**无论测试的代码如何，都应从需求和输入数据中获取预期的结果。**此时，任何实现上的错误都不会影响基准测试结果。

假设 Passage 的操作员从收据中复制了订单号。此时，搜索字段中包含了 `' a-17 '`（引号标出了输入的范围）。该订单确实存在。[查找规范](#agent-spec-example)为两个门店定义了相同的比较流程。让我们看看我们的验收检查是否能发现这种特定条件组合中的错误。

在单独的目录中放入能正常运行的 [orders.py](#agent-order-example)、[含四项测试的 test_orders.py](#agent-script-parity) 和 [check_readonly.py](#agent-acceptance-evidence)。在 **`find_status` 函数内部**找到 `key = number_key(number)`。为了故意引入一个缺陷，按下面的方式只修改这一行。

```diff
-    key = number_key(number)
+    key = number_key(number) if store == "depot" else number.casefold()
```

现在，查询 Passage 的订单时，函数会保留操作员输入的订单号首尾的空格。先预测每条命令的结果，再运行命令。

| 命令 | 工作版本 | 修改了行内容的版本 |
| --- | --- | --- |
| `python3 -m unittest -v test_orders` | 所有 4 项测试都通过了 | 同样的 4 个测试都通过了 |
| `python3 check_readonly.py` | 记录保持不变 | 记录保持不变 |
| `python3 orders.py --store passage --number ' a-17 '` | “已发货”，退出码 0 | “未找到订单”，退出码 1 |

现有测试只在 Depot 查询了首尾带空格的订单号，在 Passage 查询的订单号没有空格。`check_readonly.py` 负责检查查询是否改动了订单记录。请在 `md_protocols/` 目录中用 Markdown 记录两个版本的 `orders.py`、查询带空格订单号的命令以及两个版本各自的输出。

**如何确定第五项测试的预期结果？** 假设测试用有缺陷的 `find_status` 本身的返回值来推算预期退出码。函数返回 `None`，于是测试把 1 当作预期退出码。对于 `passage / " a-17 "`，比较下面两种验证方法。

```{.text .ascii-diagram role="img" aria-label="该错误产生退出代码 1。通过相同的查找方法计算出的预期值也是 1，因此测试通过。A-17 的规范要求为 0 且已发货，所以单独的测试失败了。"}
passage / " a-17 "  -->  “未找到订单”，退出码 1
  |
  +--> 用同一个 find_status 得到预期结果
  |    “未找到订单”，退出码 1          --> 测试未发现缺陷
  |
  +--> 根据规格说明和订单 A-17 得出预期值
       “已发货”，退出码 0              --> 测试发现缺陷
```

规格说明要求忽略订单号首尾的空格。Passage 门店的 A-17 状态为“已发货”。检查程序输出是否为“已发货”，退出码是否为 0。

### 第五项测试 检查订单号首尾的空格 {#agent-regression-suite}

在实验用的 `orders.py` 中，`find_status` 查询 Passage 的订单时没有去掉输入的订单号首尾的空格。原有的四项测试都没能发现这个缺陷。先保留缺陷，等新测试运行一次后再修复。把下面的方法添加到 [test_orders.py](#agent-script-parity) 中 `OrderLookupTests` 类的末尾。

```python
    def test_spaces_in_passage_input(self):
        self.check_lookup("passage", " a-17 ", "已发货", 0)
```

运行 `python3 -m unittest -v test_orders`。五项测试中应该只有新增的测试失败，因为查询命令的退出码应为 0，实际却是 1。把改动的那行代码恢复为 `key = number_key(number)`，再运行一次。现在五项测试应该全部通过。把更新后的 `test_orders.py` 复制到实际项目中，与正确的 `orders.py` 放在同一目录下，再运行一次测试。以后修改代码时可以复用这组测试。

!!! result-check "如何验证结果"
    打开关于 `test_spaces_in_passage_input` 的 `unittest` 报告。该测试应该会失败，因为在对 Passage 进行查找时，对订单号中的前导或尾随空格的处理不当。如果在导入模块时测试就失败了，测试就不会继续进行到查找步骤。

### 如何检验验收测试本身 {#agent-verifier-audit}

!!! principle "工程原则"
    过于严格的测试可能会拒绝正确的实现。**验收测试应检查规范要求的行为。** 如果只要求返回正确的订单状态，逐条扫描记录和按索引查找都符合要求。这样，即使更换查找算法，也无需改写验收标准。

请让负责验收的智能体了解相关规范和现有的测试。这五项测试已经涵盖了两个门店和订单号 A-17 以及 B-04 的所有四种组合情况。为了进行独立的检查，可以修改一个由规范允许的输入条件。在另一个会话中，请另一位智能体从原始的订单记录中推导出预期的状态。将那个结果与与操作员协商一致的查找规则比较。

**使用两个空格来指定 Depot。** 在包含 `orders.py` 和 `test_orders.py` 的目录中，用两个空格来指定 Depot 中的 `b-04`。在 Bash 中，引号可以保留参数中的空格。在查找之后立即打印退出代码。

```sh
python3 orders.py --store depot --number '  b-04  '
echo $?
```

按规格说明，订单号首尾的空格和字母大小写都不应影响查询结果。Depot 门店的订单 B-04 状态为“打包中”。预期输出这段文字，退出码为 0。

**五项测试能发现空格没有去干净的问题吗？** 用 Python 3.9 或更高版本，在单独的代码副本中找到 `number_key`，把 `text.strip().casefold()` 替换为 `text.removeprefix(" ").removesuffix(" ").casefold()`。新的表达式在首尾各只去掉一个空格。运行 `python3 -m unittest -v test_orders`，再用首尾各有两个空格的订单号查询。五项测试全部通过，查询却输出“未找到订单”，退出码为 1。恢复 `text.strip().casefold()`，检查新增用例能否再次通过。后面的练习仍使用原来的五项测试。

在干净的源代码 checkout 环境中，测试 **你打算发布的版本**。例如，在不进行任何本地编辑的情况下，检出目标 Git 提交。让测试运行器将存储和订单号传递给 `orders.py`，捕获状态和执行代码，然后将两者与预期值比较。为被测试的程序提供一个独立的文件目录。该目录不得更改预期结果或最终报告。

如果智能体建议在测试过程中更改订单的预期状态，请向负责支持的人员确认是搜索规则发生了变化，还是订单本身发生了变化。

| 检查可能会出错的情况 | 如何在产品发布之前进行检测 |
| --- | --- |
| 让有已知缺陷的程序通过了验收 | 用两个版本分别在 Passage 查询 `" a-17 "`。有缺陷的版本应显示“未找到订单”，修复后的版本应显示“已发货”。 |
| 拒绝了正确的实现 | 假设程序预先按门店和订单号建立索引。如果规范只要求返回正确的订单状态，按索引查找和逐条扫描记录这两种实现都应通过测试。若要限定某个内部函数的调用次数，还得单独说明理由。 |

额外测试是否合理，要看事先与用户达成了什么约定。如果规格说明没有规定怎样处理订单号中间的连字符，隐藏测试就不应事后增加这条要求。漏测一个场景也不能说明作者有什么意图。所谓 *reward hacking*，是指利用评估方式的漏洞得到了高分，实际任务却仍未解决。公开测试和预留测试的结果差异明显时，值得进一步调查原因。

!!! analogy "生活中的类比"
    想象一下，在维修之后，你用把手提起一个空行李箱。然后，你往行李箱里装些物品，再将其沿着轮子移动。这两种尝试都成功了。然而，当带着物品提起行李箱时，把手变得松动了。买家可以预期，行李箱及其内容物都能被一起提起。带着物品提起行李箱就是用来测试这种组合的效果。螺丝的颜色对把手的强度没有任何影响。

在验收日志中的 `md_protocols/` 目录下记录经过测试的修订版本和实际响应。发送一份简短的摘要给支持部门。如果由其他智能体接管任务，则将其赋予[任务上下文](#agent-context)和[已完成检查的日志](#agent-work-journal)。

我们已经确定了程序返回的结果。下一章将展示[如何检查智能体的测试能否检测出错误的答案](#agent-test-audit)。

!!! result-check "如何验证结果"
    想象一下，用索引查找来替代对订单的循环处理。即使消息和退出代码保持不变，测试仍然开始失败，实际上它是在检查哪个要求？如果规范将搜索算法的实现留给开发者，就应该去掉测试对这种选择的依赖。
