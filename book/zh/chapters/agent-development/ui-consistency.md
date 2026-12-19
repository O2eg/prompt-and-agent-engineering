# 智能体辅助开发中如何保持图形用户界面（UI）的一致性 {#agent-ui-consistency data-edition-fallback="agent-harness-interfaces"}

假设用户对“创建文件夹”对话框已经非常熟悉，知道在哪里输入名称、点哪个按钮。你让智能体添加一个“创建分组”对话框。智能体复用了项目里的输入框和按钮，分组也能正确保存。为什么用户还得四处寻找那个熟悉的按钮？

**UI** 是 *user interface*（用户界面）的缩写。下面用两个对话框说明如何向智能体描述应用的图形界面。哪些元素可以直接用项目组件库里的组件？它们该放在哪里？用户操作时，界面该如何响应？

## 为什么有了 UI 组件库，对话框风格仍然不统一？ {#agent-ui-composition}

!!! principle "工程原则"
    **给智能体看完整的对话框，并解释每个元素的用途。** UI 组件库可能提供好几种按钮。该突出哪个按钮、操作失败时在哪里显示原因，都要结合用户正在做的事来决定。

**试着评审下面两个原型。** 两个对话框里，用户输入的名称都已被占用。团队认可了第一个原型。智能体用同一套组件做出了第二个。用户原本很熟悉创建操作，哪些变化会让他需要重新寻找操作入口？

<div role="img" aria-label="“创建文件夹”对话框的标题居左，错误信息在输入框下方，右下角依次是“取消”和突出显示的“创建”。“创建分组”对话框的标题居中，按钮移到左边，顺序颠倒，突出显示的是“取消”，错误信息在按钮下方。">
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,21rem),1fr));gap:1rem;margin:1rem 0">
  <div style="display:grid;gap:.45rem">
    <strong><code>A</code>. 已通过评审的对话框</strong>
    <div style="background:var(--panel);border:1px solid var(--line-strong);border-radius:.5rem;padding:1.2rem">
      <div style="font-size:1.15em;font-weight:700;margin-bottom:1rem">创建文件夹</div>
      <div style="font-size:.9em;color:var(--muted)">名称</div>
      <div style="margin-top:.25rem;padding:.45rem .7rem;border:1px solid var(--line-strong);border-radius:.3rem;background:var(--input-bg)">材料</div>
      <div style="color:var(--quiz-incorrect);font-size:.9em;margin-top:.25rem">该名称已被使用</div>
      <div style="display:flex;flex-wrap:wrap;justify-content:flex-end;gap:.6rem;margin-top:1rem">
        <span style="padding:.3rem .9rem;border:1px solid var(--line-strong);border-radius:.3rem">取消</span>
        <span style="padding:.3rem .9rem;border:1px solid var(--accent);border-radius:.3rem;background:var(--accent);color:var(--accent-contrast);font-weight:700">创建</span>
      </div>
    </div>
  </div>
  <div style="display:grid;gap:.45rem">
    <strong><code>B</code>. 新对话框</strong>
    <div style="background:var(--panel);border:1px solid var(--line-strong);border-radius:.5rem;padding:1.2rem">
      <div style="font-size:1.15em;font-weight:700;margin-bottom:1rem;text-align:center">创建分组</div>
      <div style="font-size:.9em;color:var(--muted)">名称</div>
      <div style="margin-top:.25rem;padding:.45rem .7rem;border:1px solid var(--line-strong);border-radius:.3rem;background:var(--input-bg)">材料</div>
      <div style="display:flex;flex-wrap:wrap;gap:.6rem;margin-top:1rem">
        <span style="padding:.3rem .9rem;border:1px solid var(--line-strong);border-radius:.3rem">创建</span>
        <span style="padding:.3rem .9rem;border:1px solid var(--accent);border-radius:.3rem;background:var(--accent);color:var(--accent-contrast);font-weight:700">取消</span>
      </div>
      <div style="color:var(--quiz-incorrect);font-size:.9em;margin-top:.25rem">该名称已被使用</div>
    </div>
  </div>
</div>
</div>

**对话框 `B` 有哪些变化？** “取消”移到了“创建”右侧，还用上了主操作的颜色。用户改好名称，习惯性地点一下高亮按钮，就可能丢掉刚才的输入。整组按钮移到了左边，标题改为居中，错误提示也移到了按钮下方，离需要修改的输入框更远了。

<details open>
  <summary style="cursor:pointer;color:var(--accent-fg);font-weight:700">修改后的“创建分组”对话框</summary>
  <div role="img" aria-label="修改后的对话框。标题居左，错误信息在输入框下方，操作按钮在右下角，“创建”按钮突出显示。" style="max-width:32rem;margin:1rem auto;background:var(--panel);border:1px solid var(--line-strong);border-radius:.5rem;padding:1.2rem">
    <div style="font-size:1.15em;font-weight:700;margin-bottom:1rem">创建分组</div>
    <div style="font-size:.9em;color:var(--muted)">名称</div>
    <div style="margin-top:.25rem;padding:.45rem .7rem;border:1px solid var(--line-strong);border-radius:.3rem;background:var(--input-bg)">材料</div>
    <div style="color:var(--quiz-incorrect);font-size:.9em;margin-top:.25rem">该名称已被使用</div>
    <div style="display:flex;flex-wrap:wrap;justify-content:flex-end;gap:.6rem;margin-top:1rem">
      <span style="padding:.3rem .9rem;border:1px solid var(--line-strong);border-radius:.3rem">取消</span>
      <span style="padding:.3rem .9rem;border:1px solid var(--accent);border-radius:.3rem;background:var(--accent);color:var(--accent-contrast);font-weight:700">创建</span>
    </div>
  </div>
</details>

这两个对话框都只需填写名称就能创建对象，适合共用模板。如果是确认永久删除的对话框，就得单独考虑提供哪些操作，以及默认选中哪一项更安全。

**项目的设计系统需要记录哪些决策**

| 层次 | 在项目中查什么 | 智能体容易犯的错误 |
| --- | --- | --- |
| 设计令牌（design tokens，即有名称的样式值） | 当前主题的错误提示色、标题字体、输入框的标准间距。 | 把浅色主题的颜色写死在代码里，导致文字在深色主题下难以辨认。 |
| UI 组件库 | 自带标签和错误提示的输入框、主按钮和次按钮。 | 在当前页面复制一份按钮代码，却漏掉了等待响应时的状态。 |
| 对话框模板 | 标题、内容和操作区的布局。 | 重新排列对话框，改变了用户熟悉的操作顺序。 |
| 交互规则 | 焦点移到哪里？按回车键会怎样？出错后如何保留用户的输入？ | 界面看起来一样，但双击按钮会发出两次请求。 |

这里的名称和布局只适用于示例应用。换个平台或换用书写方向不同的语言，控件的顺序可能也会变。比较时要选用途相同的窗口，并保持其他条件一致。

!!! result-check "如何验证结果"
    假如让智能体把所有按钮都换成组件库里的按钮，就能修好对话框 `B` 吗？这两个按钮原本就来自组件库。先恢复主操作、按钮顺序和错误提示的位置，再检查用户修改名称后会发生什么。

## 如何让智能体创建符合应用风格的对话框 {#agent-ui-brief}

!!! principle "工程原则"
    **动手改代码前，让智能体先找一个用户操作步骤相似的对话框。** 请它说明哪些部分可以复用，还缺什么。如果从空窗口做起，团队早已定好的几十个细节，智能体都要重新决定一遍。

假设要让智能体添加“创建分组”对话框。该参考哪一个已有窗口？“创建文件夹”只有一个名称输入框，并且会检查重名。“管理分组成员”里有表格、搜索框和批量操作。只看“分组”两个字，智能体可能会选后者。看用户的操作步骤，前者更合适。

**写代码前可以这样交代任务**

> 阅读项目的对话框设计规范，查看 UI 组件库和两个操作相似的对话框。找出只需输入名称就能创建对象的通用模板。列出相关文件、组件和已支持的状态。确认哪些旧对话框属于例外。
>
> 说明“创建分组”对话框里标题、边距、输入框、按钮和错误信息的布局。描述用户用键盘输入名称、等待服务器响应、改名后重新提交的过程。列出与“创建文件夹”的差异，并说明每处差异对应哪条需求。
>
> 暂时不要改代码。如果缺少组件，请说明缺少哪种行为，还有哪些地方需要它。

在示例应用中，智能体找到了 `CreateByNameDialog`。这个组件已经处理了标题、输入框、错误提示和按钮顺序。调用时只需传入对应的本地化文案和保存操作。“创建分组”可以复用它，并调用分组自己的 API。若连创建文件夹时的权限检查也照搬过来，就会出错。

**确认方案时，明确哪些差异可以接受。** 让智能体在同样的条件下展示新旧对话框。复用的组件清单有助于评审代码，截图和交互测试则能检验用户看到了什么、能做什么。

**给下一个智能体留下什么？** “创建分组”通过验收后，让智能体[把做法整理成项目规则](#agent-rule-adoption)，写入对话框代码所在目录的 `AGENTS.md`。

> 如果只需输入名称就能创建对象，使用 `CreateByNameDialog`，参考“创建文件夹”和“创建分组”对话框。按钮顺序和错误提示位置由模板决定。遇到重名时保留输入的文本，让用户可以直接修改。等待服务器响应期间，再按一次回车键也不能发出第二个请求。如果创建对象还需要其他字段，先在项目中找一个字段相似的表单。

!!! result-check "如何验证结果"
    让智能体设计一个给分组改名的对话框。它和“创建分组”有什么区别？需要显示当前名称、确定用户没改名称就确认时如何处理，还要验证取消操作的结果。如果创建流程没有提供答案，智能体应该寻找已有的重命名示例，或请开发者澄清需求。

## 如何与智能体一起检查对话框的外观 {#agent-ui-review}

!!! principle "工程原则"
    **评审新对话框时，分别检查组件选择、布局和交互行为。** 看源码能知道颜色取自哪里，看截图能判断文字是否清晰。要验证键盘操作，还得运行应用。

| 检查方式 | 让智能体做什么 | 能发现什么问题 |
| --- | --- | --- |
| 静态分析 | 检查页面代码是否直接调用了禁用的组件，或在本应引用设计令牌的地方写死了颜色和间距。排除已获批准的例外。 | 错误提示使用固定颜色，切换主题后不会跟着变。 |
| 架构评审 | 对照通用模板，找出新表单重复实现的行为。 | 主按钮的选择和防止重复提交的逻辑都得在两处维护。 |
| 视觉对比 | 用 [UI harness](#agent-harness-interfaces) 打开两个对话框，让它们处于相同状态，成对保存截图。 | 新对话框里的长错误提示挡住了按钮，或把部分窗口挤出了屏幕。 |
| 交互测试 | 用键盘填写表单并提交。等待测试服务器响应时再次尝试提交，统计实际发出的请求数。 | 焦点丢失、输入的名称消失，或一次操作创建了两个分组。 |

**选择对比场景。** 在测试数据中准备一个文件夹和一个分组，给两者取相同的长名称。分别打开空表单，输入这个已被占用的名称，等错误提示出现后再修改名称并保存。用浅色和深色主题分别试一遍，再缩小窗口，切换到另一种标签较长的受支持语言。还要试试服务器响应很慢的情况。优先选择产品过去出过问题的条件组合。

**智能体独立评审指南**

> 在同一版应用中打开“创建文件夹”和“创建分组”两个对话框，保持相同的窗口大小和文字缩放比例。对比标题、字段、错误提示、按钮以及焦点移动的顺序。每发现一处差异，就附上两张对照截图或一份操作记录。指出涉及哪个组件、对用户有什么影响，以及依据哪条规则比较。单独列出允许存在的差异。不要改动代码和参考截图。

如果智能体客户端无法启动应用，或模型无法处理图片，可以让智能体检查测试脚本，再把截图交给开发者评审。报告中要分清哪些结论来自源码检查，哪些来自实际的截图对比。

!!! result-check "如何验证结果"
    假设截图显示，等待服务器响应时“创建”按钮已禁用。让智能体在等待期间再按一次回车键。核对日志和新建分组的标识符，确认有没有多建一个分组。仅凭截图无法判断这一点。

## 视觉回归测试如何使用基准截图 {#agent-ui-golden}

!!! principle "工程原则"
    **先和团队确认新对话框应该是什么样子。** 将评审通过的截图保存为后续版本的基准。自动对比能发现界面变了，是否接受这些变化由团队决定。

视觉回归测试把当前截图与同一窗口在相同状态下的基准截图做对比。基准图也叫 *golden image*，相应的测试叫 *golden test*。设计“创建分组”时可以参考“创建文件夹”的布局。这两个窗口的标题不同，即使布局正确，逐像素对比也会报出差异。

1. **准备可复现的界面状态。** 固定数据、语言、主题、字体、缩放比例和窗口大小。等待内容加载完毕、动画结束。如果画面里有时钟，就为测试设定固定时间。必要时为各个平台分别保存基准图。
2. **评审通过后保存第一张基准图。** 例如，`create-group/duplicate-name.dark.ru.png` 可以表示创建分组时出现重名提示的画面，使用深色主题和俄语界面。记下测试命令和运行环境。可以用 [Playwright 的快照对比](https://playwright.dev/docs/test-snapshots)或 [Flutter 的 matchesGoldenFile](https://api.flutter.dev/flutter/flutter_test/matchesGoldenFile.html) 比较图片。
3. **发现差异后，检查三张图。** 打开基准图、当前截图和差异图。如果所有标签都偏移了，先查字体和缩放比例。如果只有一行文字被截断，检查容器大小和译文。放宽容差可能掩盖真正的缺陷。
4. **区分修复缺陷和更新基准图。** 如果界面意外发生变化，就恢复原定布局。如果是有意调整，在评审时展示受影响的状态，获批后将基准图和实现一起更新。不要每次测试失败都让智能体自动重录所有截图。

!!! result-check "如何验证结果"
    在应用的独立副本中，交换主按钮和次按钮的位置。图像对比应该能发现变化。再把按钮换回去，只改回车键的处理逻辑，让它发出两次请求。这时截图可能仍与基准图一致，键盘测试应该能发现重复提交。

## 何时扩展 UI 组件库，如何检查应用的各个界面 {#agent-ui-audit}

!!! principle "工程原则"
    **批量修改页面前，先弄清楚开发者和智能体为什么绕开了现成的 UI 组件。** 如果组件库缺少必要的状态，光靠禁止各团队自行实现，还是解决不了大家遇到的共同问题。

| 多个页面上反复出现的现象 | 改 UI 组件库前先查什么 |
| --- | --- |
| 已有合适的组件，智能体却找不到。 | 能在目录中按用户任务的名称找到示例吗？示例中有项目规则的链接吗？ |
| 每次使用组件都要写一遍相同的封装代码。 | 能否简化调用，或把共同行为移到模板中？ |
| 表单无法在对应字段旁显示服务器返回的错误。 | 其他表单也有同样的需求吗？能否增加这个状态，同时保持原有行为？ |
| 说明文档指向了已弃用的组件。 | 修正链接后，换一个智能体，能否在没有提示的情况下找到可用版本？ |
| 确实缺少所需组件。 | 哪些任务需要它？它应该支持哪些状态和交互方式？ |

**怎样扩展组件库？** 假设三个表单各自实现了一个“重试”按钮，列表加载失败时就会显示。先确认三种情况下重复读取都安全，再把重新加载列表的函数作为可选参数传给公共组件。在组件目录里展示正常状态和带重试按钮的错误状态。先迁移一个表单，验证其他表单在不传新参数时仍然正常，再迁移其余表单。如果操作会创建记录，还要单独评估重试导致重复创建的风险。

**怎样让智能体独立开展检查？** 假设应用有 150 个页面。先挑出五个不同的页面，其中要有符合规范的例子、已知的违规情况和有充分理由的例外。将智能体的发现与界面开发者的检查结果对照，再启动[长时间运行的检查任务](#agent-autonomy-fit)。

> 列出沿应用操作流程能到达的页面，另外找出由代码打开的对话框。分别与对应模板比较。以只读方式检查项目，使用测试数据运行各个场景。每检查十个页面保存一次报告。最多用两小时。如果无法继续访问应用，或者发现规则相互矛盾，提前停止。
>
> 每个问题都要注明页面、文件、涉及的组件、违反的规则和相应证据。单独列出只能查看源码的页面。将原因相同的问题归在一起，保留尚未验证的状态清单。不要改实现代码或基准图。

**如何解读报告。** 在这个例子中，智能体找到了 150 个界面，逐一检查了代码。其中 120 个能打开，18 个有长标签遮住主按钮的问题。如果这 18 个界面中有 15 个共用同一个模板，先在模板里复现问题。另外 3 个需要单独检查。尚未打开的 30 个界面仍需做视觉检查。

确定修复方案后，在单独的分支上修改共用模板。分别用常规文案和较长的译文展示效果。先检查所有已在使用该模板的页面，包括从未收到过问题反馈的页面，再把修改推广到其他窗口。组件库和自动化检查中发现的不足也要一并处理。

!!! result-check "如何验证结果"
    用同一批页面重复检查，对照上次发现的问题和事先约定的例外。如果智能体上次打开了 120 个页面，这次只打开 90 个，问题数量减少可能只是因为检查范围缩小了。分别列出已修复的问题、新出现的问题和这次没能验证的场景。
