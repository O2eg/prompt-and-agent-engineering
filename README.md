# Prompt Engineering and Agentic Software Development

[English](https://o2eg.github.io/prompt-and-agent-engineering/en/book.html) · [Русский](https://o2eg.github.io/prompt-and-agent-engineering/ru/book.html) · [Español](https://o2eg.github.io/prompt-and-agent-engineering/es/book.html) · [简体中文](https://o2eg.github.io/prompt-and-agent-engineering/zh/book.html) · [한국어](https://o2eg.github.io/prompt-and-agent-engineering/ko/book.html) · [Offline editions](dist/) · [Agent skills](skills/README.md)

<details>
<summary><strong>Русский · Промпт-инженерия и агентная разработка</strong></summary>

**Как команде быстрее выпускать функции с помощью агентов и не тратить выигранное время на переделки?**

В этом [учебнике и справочнике](https://o2eg.github.io/prompt-and-agent-engineering/ru/book.html) разобран путь от первой заявки до реализации, независимого ревью и приёмки. Разработчик может адаптировать для своего проекта правила работы агентов, навыки, сценарии проверок и промпты для ревьюеров.

![Карта тем агентной разработки с разделами о планировании задач, инженерных навыках, покрытии кода тестами и ревью](docs/screenshots/reader-ru.png)

## 16 навыков для агентов-разработчиков

В [библиотеке навыков](skills/README.md) собраны приёмы из учебника в виде инструкций для агента. Например, [`project-onboarding`](skills/project-onboarding/SKILL.md) помогает разобраться в незнакомом коде, [`test-audit`](skills/test-audit/SKILL.md) проверяет, какие ошибки пропускают тесты, а [`stabilization-review`](skills/stabilization-review/SKILL.md) помогает решить, можно ли браться за следующую функцию.

Чтобы попробовать один навык, скопируйте папку [`skills/test-audit/`](skills/test-audit/) целиком в каталог из таблицы. Путь указан от корня вашего Git-проекта. Откройте новый сеанс и напишите задачу после команды.

| Клиент | Каталог в проекте | Начало запроса |
| --- | --- | --- |
| [Codex CLI](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/` | `$test-audit` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `/test-audit` |
| [Kimi Code CLI](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills.html) | `.agents/skills/` | `/skill:test-audit` |

> `$test-audit` К сообщению можно прикрепить до 10 файлов включительно. Какой тест упадёт, если приложение начнёт отклонять ровно 10 вложений? Покажи проверку или объясни, какой проверки не хватает. Файлы не меняй.

[Как подключить навыки для всех проектов и проверить, что клиент их видит](skills/README.md#install-and-verify-skills)

## Эффективная работа с агентами

| Инженерный вопрос | Техники и примеры |
| --- | --- |
| Когда нужны правила проекта, навык или harness? | В [`AGENTS.md`](book/ru/chapters/agent-development/06-project-harness.md) закреплены соглашения и границы модулей. [Навык (skill)](book/ru/chapters/agent-development/05-skills.md) подсказывает агенту, когда запускать проверку и чем подтвердить результат. В [примере с harness](book/ru/chapters/agent-development/growing-the-harness.md) разовые скрипты превращаются в проверки API и UI, которые агент может использовать в следующих задачах. |
| Какой объём работы поручить агенту за один раз? | В [ТЗ на одну страницу](book/ru/chapters/agent-development/03-spec-driven.md) каждое требование связано с наблюдаемым результатом. На примере [разбиения функции на инкременты](book/ru/chapters/agent-development/multi-session-changes.md) видно, что пользователь может проверить после каждой правки. |
| Когда пора приостановить разработку и провести ревью? | [Повод остановиться](book/ru/chapters/agent-development/10-code-entropy.md) возникает, когда экран обходит сервис или в коде появляется вторая реализация бизнес-правила. [Независимые ревьюеры](book/ru/chapters/agent-development/11-cross-agent-review.md) проверяют одну ревизию с разных сторон, выявляя нарушения архитектуры, регрессии и пробелы в тестах. |
| Можно ли доверять тестам, которые написал агент? | В [упражнении на Python](book/ru/chapters/agent-development/09-acceptance.md) четыре теста проходят даже с известным дефектом. Пятый воспроизводит сбой при поиске заказа и проверяет исправление по независимому эталону. |
| Как передать незавершённую задачу другому агенту? | В [протоколе сеанса](book/ru/chapters/agent-development/08-execution-patterns.md) остаются ревизия, команды, фактические результаты и открытый вопрос. Следующий агент может повторить последнюю проверку без доступа к прежней переписке. |

**Действительно ли новый навык или harness экономит усилия команды?** В книге разобрано сравнение одинаковых задач в новых сеансах. Учитываются доля работ, прошедших приёмку, число вмешательств разработчика и стоимость всех попыток, включая неудачные.

## Промпты и оценка качества приложений на базе LLM

- **Построение промпта.** На примерах [few-shot и ReAct](book/ru/chapters/fundamentals/prompting.md) видно, как образцы ответов и результаты вызова инструментов направляют модель. В [шаблоне классификации](book/ru/chapters/prompt-order/prompt-template.md) разобраны неполные данные и решения, которые можно перенести в код.
- **Поиск регрессий.** [Контрольный эксперимент](book/ru/chapters/prompt-order/case-study.md) позволяет выделить влияние порядка инструкций. В другом [учебном примере](book/ru/chapters/fundamentals/production.md) промпт исправляет 15 ошибок на 100 обращениях и добавляет пять новых. По среднему баллу не видно, какие случаи перестали работать.
- **Диагностика неверных ответов.** В [примере с поиском по документам](book/ru/chapters/fundamentals/quality-and-safety.md) нужное правило есть в результатах поиска, но приложение не включает его в промпт. Модель точно цитирует другое правило и даёт неверный ответ. [Справочник по декодированию](book/ru/chapters/decoding/parameter-reference.md) помогает разобраться с нестабильными ответами, повторами и преждевременной остановкой генерации.

Во всех пяти версиях есть полнотекстовый поиск, карты тем, упражнения на Python и проверки знаний с объяснениями ответов. Вводный маршрут рассчитан на инженера без опыта в машинном обучении.

![Разбор двух вопросов об окупаемости доработки harness и о том, как убедиться, что ускоренные тесты по-прежнему находят ошибку](docs/screenshots/quiz-ru.png)

</details>

<details>
<summary><strong>Español · Ingeniería de prompts y desarrollo de software con agentes</strong></summary>

**¿Cómo puede un equipo entregar funcionalidades con agentes de programación sin dedicar el tiempo ahorrado a rehacer el trabajo?**

Este [libro práctico y de consulta](https://o2eg.github.io/prompt-and-agent-engineering/es/book.html) sigue una funcionalidad desde la petición inicial hasta la implementación, la revisión independiente y las pruebas de aceptación. Puedes adaptar a tu proyecto las reglas de trabajo, las habilidades de los agentes, los escenarios de prueba y los prompts de revisión.

![Mapa de temas del desarrollo con agentes, con secciones sobre planificación, competencias de ingeniería, cobertura de pruebas y revisión de código](docs/screenshots/reader-es.png)

## 16 habilidades para agentes de programación

La [biblioteca de habilidades](skills/README.md) convierte las técnicas del libro en instrucciones para el agente. Usa [`project-onboarding`](skills/project-onboarding/SKILL.md) para seguir una operación en código que aún no conoces, [`test-audit`](skills/test-audit/SKILL.md) para detectar fallos que se les escapan a las pruebas o [`stabilization-review`](skills/stabilization-review/SKILL.md) para decidir si conviene empezar la siguiente funcionalidad.

Para probar una habilidad, copia la carpeta [`skills/test-audit/`](skills/test-audit/) completa en el directorio indicado, relativo a la raíz de tu proyecto Git. Abre una sesión nueva y escribe tu petición después del comando.

| Cliente | Directorio del proyecto | Inicio de la petición |
| --- | --- | --- |
| [Codex CLI](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/` | `$test-audit` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `/test-audit` |
| [Kimi Code CLI](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills.html) | `.agents/skills/` | `/skill:test-audit` |

> `$test-audit` Un mensaje admite hasta 10 archivos adjuntos. ¿Qué prueba fallaría si la aplicación rechazara los mensajes con exactamente 10 adjuntos? Muéstrame la aserción o explica qué comprobación falta. No modifiques los archivos.

[Cómo instalar habilidades para todos tus proyectos y comprobar que el cliente las detecta](skills/README.md#install-and-verify-skills)

## Cómo trabajar con agentes de programación

| Pregunta | Técnicas y ejemplos |
| --- | --- |
| ¿Qué conviene incluir en las reglas del proyecto, en una habilidad o en el entorno de ejecución? | [`AGENTS.md`](book/es/chapters/agent-development/06-project-harness.md) recoge las convenciones y los límites entre módulos. Una [habilidad (skill)](book/es/chapters/agent-development/05-skills.md) indica al agente cuándo ejecutar una comprobación y qué pruebas aportar. El [ejemplo de harness](book/es/chapters/agent-development/growing-the-harness.md) muestra cómo convertir scripts de un solo uso en comprobaciones reutilizables de la API y de la interfaz. |
| ¿Cuánto trabajo conviene delegar de una vez? | Una [especificación de una página](book/es/chapters/agent-development/03-spec-driven.md) vincula cada requisito con un resultado observable. Al [dividir una funcionalidad en incrementos](book/es/chapters/agent-development/multi-session-changes.md), se ve qué puede comprobar el usuario tras cada cambio. |
| ¿Cuándo conviene detener el desarrollo y revisar el código? | Una pantalla que se salta la capa de servicio o una regla de negocio implementada dos veces son [señales de alerta](book/es/chapters/agent-development/10-code-entropy.md). Varios [revisores independientes](book/es/chapters/agent-development/11-cross-agent-review.md) examinan la misma versión en busca de problemas de arquitectura, regresiones y lagunas en la cobertura de las pruebas. |
| ¿Puedo confiar en las pruebas que escribió el agente? | En un [ejercicio de Python](book/es/chapters/agent-development/09-acceptance.md), cuatro pruebas pasan a pesar de un defecto conocido. Una quinta reproduce el fallo al buscar un pedido y verifica la corrección con un registro independiente. |
| ¿Cómo puede otro agente retomar una tarea interrumpida? | El [registro de la sesión](book/es/chapters/agent-development/08-execution-patterns.md) documenta la versión del código, los comandos, los resultados y la duda pendiente. El siguiente agente puede repetir la última comprobación sin consultar el chat anterior. |

**¿Qué mejora aporta una nueva habilidad o un cambio en el harness?** El libro explica cómo comparar las mismas tareas en sesiones nuevas. El equipo mide qué proporción de las entregas supera las pruebas de aceptación, cuántas veces debe intervenir una persona y cuánto cuestan todos los intentos, incluidos los fallidos.

## Diseño de prompts y evaluación de aplicaciones con modelos de lenguaje

- **Diseño de prompts.** Los [ejemplos de few-shot y ReAct](book/es/chapters/fundamentals/prompting.md) muestran cómo orientar al modelo mediante ejemplos y resultados de herramientas. Una [plantilla de clasificación](book/es/chapters/prompt-order/prompt-template.md) aborda los datos incompletos y las decisiones que conviene resolver en el código.
- **Detección de regresiones.** Un [experimento controlado](book/es/chapters/prompt-order/case-study.md) permite aislar el efecto del orden de las instrucciones. En [otra comparación](book/es/chapters/fundamentals/production.md), un cambio de prompt corrige 15 errores en 100 casos e introduce cinco nuevos. La media oculta qué casos han empezado a fallar.
- **Diagnóstico de respuestas incorrectas.** En este [ejemplo de búsqueda en documentos](book/es/chapters/fundamentals/quality-and-safety.md), el buscador encuentra la regla adecuada, pero la aplicación la omite al preparar el prompt. El modelo cita otra regla con exactitud y da una respuesta incorrecta. La [guía de decodificación](book/es/chapters/decoding/parameter-reference.md) ayuda a investigar respuestas inestables, repeticiones e interrupciones prematuras.

Las cinco ediciones incluyen búsqueda de texto completo, mapas de conceptos, ejercicios ejecutables en Python y pruebas con explicaciones. La ruta inicial no requiere experiencia previa en aprendizaje automático.

![Dos respuestas explicadas sobre cuándo compensa optimizar el harness y cómo comprobar si las pruebas más rápidas siguen detectando un fallo conocido](docs/screenshots/quiz-es.png)

</details>

<details>
<summary><strong>简体中文 · 提示词工程与智能体辅助软件开发</strong></summary>

**团队怎样借助编程智能体加快功能交付，又避免把省下来的时间花在返工上？**

[这本实用教材](https://o2eg.github.io/prompt-and-agent-engineering/zh/book.html)以一项功能的开发为例，从最初的需求讲到代码实现、独立审查和验收，也可供日常开发时查阅。你可以根据自己的项目调整书中的项目规则、智能体技能、测试场景和代码审查提示词。

![智能体辅助软件开发主题图，展示任务规划、工程技能、测试覆盖率和代码评审等内容](docs/screenshots/reader-zh.png)

## 16 项编程智能体技能

[技能库](skills/README.md)把书中的工程方法整理成了智能体可以直接使用的指令。用 [`project-onboarding`](skills/project-onboarding/SKILL.md) 在陌生代码中追踪一项功能的执行路径，用 [`test-audit`](skills/test-audit/SKILL.md) 找出测试会漏掉的缺陷，用 [`stabilization-review`](skills/stabilization-review/SKILL.md) 判断能否开始开发下一个功能。

想先试用一项技能，可以把整个 [`skills/test-audit/`](skills/test-audit/) 文件夹复制到下表对应的目录中。路径均相对于 Git 项目根目录。新建会话，在命令后写下具体要求。

| 客户端 | 项目目录 | 请求开头的命令 |
| --- | --- | --- |
| [Codex CLI](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/` | `$test-audit` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `/test-audit` |
| [Kimi Code CLI](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills.html) | `.agents/skills/` | `/skill:test-audit` |

> `$test-audit` 每条消息最多允许添加 10 个附件。如果应用开始拒绝恰好带有 10 个附件的消息，哪项测试会失败？请指出对应的断言，或者说明还缺少什么检查。不要修改文件。

[如何为所有项目安装技能并确认客户端能找到它们](skills/README.md#install-and-verify-skills)

## 如何与编程智能体高效协作

| 工程问题 | 方法与实例 |
| --- | --- |
| 项目规则、技能和运行环境（harness）各管什么？ | [`AGENTS.md`](book/zh/chapters/agent-development/06-project-harness.md) 记录项目约定和模块边界。[技能（skill）](book/zh/chapters/agent-development/05-skills.md)告诉智能体何时运行检查、需要提供哪些证据。[搭建 harness 的实例](book/zh/chapters/agent-development/growing-the-harness.md)演示如何把临时脚本变成可复用的 API 和界面检查。 |
| 一次交给智能体多少工作合适？ | [一页需求规格说明](book/zh/chapters/agent-development/03-spec-driven.md)把每条要求与可观察的结果对应起来。[将功能拆分为多个增量的例子](book/zh/chapters/agent-development/multi-session-changes.md)展示了每次改动后用户可以验证什么。 |
| 什么时候应该暂停开发新功能，先做审查？ | 界面绕过服务层、同一条业务规则出现两份实现，都是[需要暂停的信号](book/zh/chapters/agent-development/10-code-entropy.md)。[多个智能体独立审查](book/zh/chapters/agent-development/11-cross-agent-review.md)同一版本的代码，分别排查架构问题、功能回归和测试覆盖盲区。 |
| 智能体写的测试可信吗？ | 在一个 [Python 练习](book/zh/chapters/agent-development/09-acceptance.md)中，代码明明有缺陷，四项测试却全部通过。第五项测试复现了订单查询错误，并依据独立记录验证修复结果。 |
| 如何让另一个智能体接手中断的任务？ | [会话日志](book/zh/chapters/agent-development/08-execution-patterns.md)记录代码版本、执行过的命令、实际结果和待解决的问题。接手的智能体无需查看之前的对话，就能复现最后一次检查。 |

**新增技能或改进 harness 之后，团队真的省力了吗？** 书中介绍了如何在新会话中重复执行同一组任务并比较结果。团队可以统计验收通过率、开发者介入次数，以及包括失败尝试在内的总成本。

## 提示词设计与大语言模型应用评估

- **设计提示词。** [少样本提示和 ReAct 实例](book/zh/chapters/fundamentals/prompting.md)展示了示例和工具返回结果如何引导模型。[分类模板](book/zh/chapters/prompt-order/prompt-template.md)介绍了怎样处理信息缺失，以及哪些判断适合交给代码完成。
- **发现回归。** [对照实验](book/zh/chapters/prompt-order/case-study.md)单独考察指令顺序对结果的影响。在[另一组对比](book/zh/chapters/fundamentals/production.md)中，修改提示词纠正了 100 个案例中的 15 个错误，同时引入了 5 个新错误。只看平均分，很难发现哪些原本正确的案例出了问题。
- **排查错误答案。** 在这个[文档检索示例](book/zh/chapters/fundamentals/quality-and-safety.md)中，检索系统找到了适用的规定，但应用在构建提示词时漏掉了它。模型准确地引用了另一条规定，却答错了问题。[解码参数速查表](book/zh/chapters/decoding/parameter-reference.md)帮助定位输出不稳定、内容重复和生成提前停止的原因。

五个语言版本均提供全文搜索、概念图、可运行的 Python 练习和带答案解析的测验。入门路线无需机器学习基础。

![两道题的答案解析，说明改进 harness 需要多久才能收回投入的时间，以及如何验证提速后的测试仍能发现已知缺陷](docs/screenshots/quiz-zh.png)

</details>

<details>
<summary><strong>한국어 · 프롬프트 엔지니어링과 에이전트를 활용한 소프트웨어 개발</strong></summary>

**코딩 에이전트로 아낀 시간을 재작업에 쓰지 않으려면 어떻게 해야 할까요?**

이 [실습 교재 겸 참고서](https://o2eg.github.io/prompt-and-agent-engineering/ko/book.html)에서는 하나의 기능을 처음 요청받는 시점부터 구현, 독립적인 리뷰, 인수 검사까지 따라갑니다. 책에 나온 프로젝트 규칙과 에이전트 스킬, 테스트 시나리오, 리뷰용 프롬프트를 각자 맡은 프로젝트에 맞춰 활용할 수 있습니다.

![작업 계획, 엔지니어링 역량, 테스트 커버리지, 코드 리뷰를 한눈에 볼 수 있는 에이전트 활용 소프트웨어 개발 주제 지도](docs/screenshots/reader-ko.png)

## 코딩 에이전트를 위한 16가지 스킬

[스킬 라이브러리](skills/README.md)는 교재의 기법을 에이전트가 따를 수 있는 지침으로 정리한 것입니다. [`project-onboarding`](skills/project-onboarding/SKILL.md)으로 낯선 코드에서 기능의 실행 경로를 추적하고, [`test-audit`](skills/test-audit/SKILL.md)으로 테스트가 놓치는 결함을 찾고, [`stabilization-review`](skills/stabilization-review/SKILL.md)로 다음 기능 개발을 시작해도 될지 판단할 수 있습니다.

스킬 하나를 사용해 보려면 [`skills/test-audit/`](skills/test-audit/) 폴더 전체를 아래 표에 나온 디렉터리로 복사하세요. 경로는 Git 프로젝트 루트를 기준으로 합니다. 새 세션을 열고 명령어 뒤에 요청을 적으세요.

| 클라이언트 | 프로젝트 디렉터리 | 요청 앞에 붙일 명령어 |
| --- | --- | --- |
| [Codex CLI](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/` | `$test-audit` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `/test-audit` |
| [Kimi Code CLI](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills.html) | `.agents/skills/` | `/skill:test-audit` |

> `$test-audit` 메시지 하나에 파일을 최대 10개까지 첨부할 수 있습니다. 앱이 첨부 파일이 정확히 10개인 메시지를 거부한다면 어떤 테스트가 실패할까요? 해당 검증 코드를 보여 주거나 어떤 검사가 빠졌는지 설명해 주세요. 파일은 수정하지 마세요.

[모든 프로젝트에 스킬을 설치하고 클라이언트가 인식하는지 확인하는 방법](skills/README.md#install-and-verify-skills)

## 코딩 에이전트와 함께 일하는 방법

| 개발하다 마주치는 질문 | 방법과 예시 |
| --- | --- |
| 프로젝트 규칙, 스킬, 하네스에는 각각 무엇을 담을까요? | [`AGENTS.md`](book/ko/chapters/agent-development/06-project-harness.md)에는 프로젝트의 규칙과 모듈 경계를 기록합니다. [스킬](book/ko/chapters/agent-development/05-skills.md)은 언제 무엇을 검사하고 어떤 근거를 보고할지 알려 줍니다. [하네스 실습](book/ko/chapters/agent-development/growing-the-harness.md)에서는 한 번 쓰고 말던 스크립트를 여러 작업에 쓸 수 있는 API와 UI 검사로 바꿉니다. |
| 한 번에 얼마나 맡기는 게 좋을까요? | [한 쪽짜리 명세서](book/ko/chapters/agent-development/03-spec-driven.md)에서 요구 사항마다 관찰 가능한 결과를 연결합니다. [기능을 작은 단위로 나누는 예시](book/ko/chapters/agent-development/multi-session-changes.md)에서는 변경할 때마다 사용자가 무엇을 확인할 수 있는지 살펴봅니다. |
| 언제 기능 개발을 멈추고 리뷰해야 할까요? | 화면에서 서비스 계층을 우회하거나 같은 업무 규칙을 두 곳에 구현했다면 [잠시 멈출 때](book/ko/chapters/agent-development/10-code-entropy.md)입니다. [여러 검토자가 독립적으로](book/ko/chapters/agent-development/11-cross-agent-review.md) 같은 버전의 코드를 살펴보며 아키텍처 문제, 회귀 오류, 테스트에서 빠진 부분을 찾습니다. |
| 에이전트가 작성한 테스트를 믿어도 될까요? | [파이썬 실습](book/ko/chapters/agent-development/09-acceptance.md)에서는 알려진 버그가 있어도 테스트 네 개가 모두 통과합니다. 다섯 번째 테스트는 주문 조회 오류를 재현하고 별도의 기록과 대조해 수정 결과를 검증합니다. |
| 중단된 작업을 다른 에이전트가 어떻게 이어 갈까요? | [세션 기록](book/ko/chapters/agent-development/08-execution-patterns.md)에 코드 버전, 실행한 명령어, 실제 결과, 미해결 질문을 남깁니다. 다음 에이전트는 이전 대화를 보지 않고도 마지막 검사를 재현할 수 있습니다. |

**새 스킬이나 하네스가 실제로 도움이 됐을까요?** 같은 작업을 새 세션에서 반복해 비교하는 방법을 알아봅니다. 인수 검사를 통과한 비율과 개발자가 개입한 횟수, 실패한 시도까지 포함한 총비용을 측정합니다.

## 프롬프트 설계와 대규모 언어 모델 응용 프로그램 평가

- **프롬프트 설계.** [퓨샷과 ReAct 예시](book/ko/chapters/fundamentals/prompting.md)로 예시 답변과 도구 실행 결과가 모델의 응답에 어떤 영향을 주는지 살펴봅니다. [분류 템플릿](book/ko/chapters/prompt-order/prompt-template.md)에서는 정보가 부족한 경우의 처리 방법과 코드로 판단할 수 있는 조건을 다룹니다.
- **회귀 테스트.** [대조 실험](book/ko/chapters/prompt-order/case-study.md)으로 지시문 순서의 영향만 따로 살펴봅니다. [또 다른 비교 사례](book/ko/chapters/fundamentals/production.md)에서는 프롬프트를 고쳐 100건 중 오류 15건을 바로잡았지만 새 오류가 5건 생겼습니다. 평균 점수만 보면 어느 사례에서 새로 문제가 생겼는지 알기 어렵습니다.
- **오답 원인 찾기.** [문서 검색 예시](book/ko/chapters/fundamentals/quality-and-safety.md)에서는 검색 시스템이 질문에 맞는 규정을 찾았지만 애플리케이션이 프롬프트에서 그 규정을 빠뜨렸습니다. 모델은 다른 규정을 정확히 인용했지만 답은 틀렸습니다. [디코딩 참고 자료](book/ko/chapters/decoding/parameter-reference.md)로 답변이 일관되지 않거나 내용이 반복되거나 생성이 일찍 끝나는 원인을 살펴봅니다.

다섯 언어판 모두 전체 본문 검색, 개념 지도, 직접 실행할 수 있는 파이썬 실습, 해설이 있는 확인 문제를 제공합니다. 머신러닝 경험이 없어도 입문 과정부터 시작할 수 있습니다.

![하네스 개선에 들인 시간을 언제 회수할 수 있는지, 빨라진 테스트가 기존 결함을 여전히 찾아내는지 묻는 두 문제의 정답과 해설](docs/screenshots/quiz-ko.png)

</details>

---

**How can a team deliver features with coding agents without spending the time it saves on rework?**

This practical textbook and reference follows a feature from the first request through implementation, independent review and acceptance. Developers can adapt the book’s project rules, agent skills, test scenarios and review prompts to their own codebase.

![Agentic software development topics grouped by task planning, engineering skills, test coverage and code review](docs/screenshots/reader-en.png)

## 16 skills for coding agents

The [skill library](skills/README.md) turns techniques from the textbook into instructions an agent can follow. Use [`project-onboarding`](skills/project-onboarding/SKILL.md) to trace a feature through unfamiliar code, [`test-audit`](skills/test-audit/SKILL.md) to find defects your tests would miss, or [`stabilization-review`](skills/stabilization-review/SKILL.md) to decide whether to start the next feature.

To try one skill, copy the entire [`skills/test-audit/`](skills/test-audit/) folder into the directory shown below, relative to your Git project root. Start a new session and put your request after the command.

| Client | Project directory | Start your request with |
| --- | --- | --- |
| [Codex CLI](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/` | `$test-audit` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `/test-audit` |
| [Kimi Code CLI](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills.html) | `.agents/skills/` | `/skill:test-audit` |

> `$test-audit` A message can have up to 10 attachments. Which test would fail if the app started rejecting exactly 10? Show me the assertion or explain which check is missing. Leave my files unchanged.

[How to install skills across projects and check that your client finds them](skills/README.md#install-and-verify-skills)

## Working effectively with coding agents

| Engineering question | Techniques and examples |
| --- | --- |
| What belongs in project rules, a skill or a harness? | [`AGENTS.md`](book/en/chapters/agent-development/06-project-harness.md) records conventions and module boundaries. A [skill](book/en/chapters/agent-development/05-skills.md) tells the agent when to run a check and what evidence to report. The [harness example](book/en/chapters/agent-development/growing-the-harness.md) turns one-off scripts into reusable API and UI checks. |
| How much work should I delegate at once? | A [one-page specification](book/en/chapters/agent-development/03-spec-driven.md) ties each requirement to an observable result. A [feature split into increments](book/en/chapters/agent-development/multi-session-changes.md) shows what a user can verify after each change. |
| When should feature work pause for review? | [Warning signs](book/en/chapters/agent-development/10-code-entropy.md) include a screen bypassing a service or a second copy of a business rule. [Independent reviewers](book/en/chapters/agent-development/11-cross-agent-review.md) examine the same revision for architectural issues, regressions and gaps in test coverage. |
| Can I trust the tests the agent wrote? | In a [Python exercise](book/en/chapters/agent-development/09-acceptance.md), four tests pass even with a known bug. A fifth reproduces the failed order lookup and verifies the fix against an independent record. |
| How can another agent resume an interrupted task? | A [session handoff](book/en/chapters/agent-development/08-execution-patterns.md) captures the revision, commands, observed results and open question. The next agent can reproduce the last check without the original chat. |

**Did the new skill or harness actually help?** The book describes a way to compare the same tasks in fresh sessions. The team tracks the acceptance rate, how often a developer has to intervene and the total cost of all attempts, including failed ones.

## Prompting and evaluating LLM applications

- **Prompt design.** [Few-shot examples and ReAct](book/en/chapters/fundamentals/prompting.md) show how examples and tool results guide a model. A [classification template](book/en/chapters/prompt-order/prompt-template.md) covers missing information and decisions that belong in code.
- **Regression testing.** A [controlled experiment](book/en/chapters/prompt-order/case-study.md) isolates the effect of instruction order. In a separate [worked comparison](book/en/chapters/fundamentals/production.md), a prompt fixes 15 errors in 100 cases and introduces five new ones. The average score hides which cases broke.
- **Diagnosing wrong answers.** In this [example](book/en/chapters/fundamentals/quality-and-safety.md), the search results include the right rule, but the application leaves it out of the prompt. The model accurately quotes a different rule and gives the wrong answer. The [decoding reference](book/en/chapters/decoding/parameter-reference.md) helps investigate inconsistent output, repetition and early stopping.

All five editions include full-text search, topic maps, runnable Python exercises and knowledge checks with explanations. The introductory path assumes no prior ML experience.

![Two answers explained in the quiz on when harness improvements pay off and how to verify that faster tests still catch a known bug](docs/screenshots/quiz-en.png)
