# We write code faster. Can we still understand it? {#- data-toc-label="How to read this book"}

“If I keep writing every line of code myself, how will I keep up with colleagues who already use AI? And if I give more and more of my work to an agent, **what will I learn from?**”

Have you ever spent a day tracking down a bug that took just one line of code to fix? Suppose you’re trying to figure out why saving a profile resets the language of the user interface. By the end of the day, you know how the request travels through three services, where the user’s language preference gets lost and why all three services report success.

Now imagine an AI agent finds and fixes the bug in a minute. Your workday has barely started and you can already close the ticket. It’s easy to put a number on the time you saved. It’s much harder to tell what you missed.

**Working on software changes two things. The software itself changes, and so does your understanding of how it works.** The first change shows up in the Git history. The second pays off a month later when a colleague mentions that users keep losing their time zone settings and you already know where to look.

Early in your career, you may worry that [the easy tasks are disappearing](#agent-mentoring). Those are the tasks where you learn to make your first decisions on your own. If you’re an experienced engineer, you may have a different concern. With the help of agents, your team changed more code in a week than you could read. If you get a call in the middle of the night, will you be able to bring the system back up?

**Who gets the time you save?** If every closed ticket immediately makes room for another, you may have even less time to think. You could set some of that time aside for an experiment and [ask the agent to be your mentor](#agent-learning-roles).

> Show me how to reproduce the language reset on the version before the fix. Keep the cause to yourself for now. I’ll try to predict what data each of the three services receives and passes on. Then help me check my assumptions one at a time.

There’s another reason to keep some of the work for yourself. That moment when, after several wrong guesses, you suddenly understand what’s going on may be exactly what you love about programming.

When we decide what to delegate to an agent, we usually start with what it can do today. There’s another question worth asking. **What do I want to be able to do a year from now, and which part of today’s task should I tackle myself?**

**How to read this book**

The first three parts explain how a language model builds a response, why rearranging instructions can change it and how to tell whether a new prompt works better.

Part 4 covers software development with coding agents. We’ll investigate an app that keeps forgetting the user’s language preference to see [how a coding agent works and what you can control](#agent-development). If you already write code with agents, find out [which bugs an agent’s tests can miss](#agent-test-audit) and [how to keep track of a growing system](#agent-system-understanding).

**New to machine learning?** Start with five short examples. All you need is the ability to read tables and JSON. The book provides the data. Try to predict each outcome before you read the explanation.

1. [Label four reviews](#task-acceptance). Which words express the reviewer’s own opinion of the product?
2. [Compare two prompts on 100 support tickets](#eval-paired-holdout). How many errors did the new prompt fix? How many did it introduce?
3. [Find the part of document P2 that never reached the model](#rag-evidence). Why did an accurate quotation lead to a wrong answer?
4. [Follow the selection of a single token](#greedy-sampling). When can the model pick the second most likely token?
5. [Examine a truncated JSON response](#11-temperature00-top_k1-grammar). Why can a valid beginning still leave you with an incomplete response?

**Core course** chapters form the main reading path. After the five examples, start with [how a model works](#i). Use “Next in the core course” to skip optional chapters. Save **In depth** chapters for a second pass and use **Reference** chapters as needed. The progress bar shows how many topics you’ve completed across the book.

**How much time to allow.** Plan for 17-30 hours for the core course including knowledge checks, or 22-38 hours for the entire book, including the in-depth and reference chapters. Allow another 4-8 hours for hands-on exercises. These estimates come from the Russian edition and account for text, tables, code listings, questions and rereading. Allow extra time to install software and download a model.

**Already have a task in mind?** Choose a reading path from the table.

| What you want to do | Where to start and what to read next |
| --- | --- |
| Give a model a task and verify its answer | [Define what counts as a correct answer](#task-acceptance), [check that the request fits in the context window](#11-context-window) and [compare two prompts on the same data](#eval-paired-holdout). For answers based on documents, [verify the quotation against the source](#rag-evidence). |
| Control text generation | Explore [how the decoder selects a token](#greedy-sampling), [what temperature changes](#21-temperature) and [when generation stops](#6). Use a JSON example to [test what a grammar can guarantee](#11-temperature00-top_k1-grammar). |
| Choose the wording of a prompt | Decide [whether to enforce a rule in code](#1-llm), [compare two ways of ordering prompt blocks](#2) and try the [classification template](#11_1) and [prompt checklist](#14-). |
| Decide what to delegate and review the proposed change | [Check the problem statement](#agent-spec-challenge), [decide who makes which decisions](#agent-delegation-scope) and [trace the data flow](#agent-trace-behavior). Try to [predict the consequences of a fix](#agent-review-prediction). |
| Decide when to stand your ground if an agent disagrees | [Distinguish a requirement from a hypothesis](#agent-design-brief), [consider the effects of prescribing a solution](#agent-design-pressure) and [test both arguments](#agent-design-evidence). |
| Stay independent while working with AI | Identify [which decisions need your input](#agent-skill-priorities), [find the step where you need a hint](#agent-independence) and [choose an exercise](#agent-skill-practice). |
| Learn a technology with an agent | [Choose a role for the agent](#agent-learning-roles), [ask it to review your solution](#agent-reverse-review) and [test yourself on a different task](#agent-learning-lab). |
| Mentor a junior developer | [Pick a task and decide how much help to offer](#agent-mentoring-steps). Ask the developer to [read the method contract independently](#agent-reading-docs) and [check the skill again later](#agent-mentoring-assessment). |
| Set up a project for agentic development | Look at the [project directory structure](#agent-project-records). Write down the [rules in `AGENTS.md`](#agent-repo-instructions) and [the steps for exploring the code in `S.md`](#agent-session-warmup). |
| Turn a successful solution into a reusable rule | Ask an agent to [compare examples](#agent-rule-examples), [distinguish current conventions from legacy exceptions](#agent-rule-exceptions) and [test the rule in a fresh session](#agent-rule-adoption). |
| Add a dialog to an application’s graphical user interface (UI) | [Compare two layouts](#agent-ui-composition), [tell the agent which UI kit components to use](#agent-ui-brief) and [review the result visually](#agent-ui-review). Then [save a reference screenshot](#agent-ui-golden). |
| Find inconsistencies with the design system across a project | [Ask the agent to audit the screens](#agent-ui-audit), identify states missing from shared components and [check how the dialogs behave](#agent-ui-review) after the fix. |
| Keep project documentation up to date | Decide [when to update specifications and instructions](#agent-docs-timing), [document the verification procedure in the project rules](#agent-docs-rules) and [find contradictions in Markdown files](#agent-docs-audit). |
| Set up and test an agent’s working environment (harness) | Prepare [test data and commands](#agent-harness), [limit the agent’s permissions](#agent-action-permissions) and [find out why a check failed to start](#agent-harness-levels). |
| Build a harness from an agent’s temporary scripts | [Identify common operations](#agent-harness-growth), [connect API and UI checks](#agent-harness-interfaces) and [measure token savings](#agent-harness-cost). |
| Get faster feedback on each change | [Time each stage](#agent-cycle-timing), [select tests for affected components](#agent-affected-tests), [investigate repeated work](#agent-cycle-cache) and [make the fast path available in the harness](#agent-cycle-harness). |
| Test the same version locally, in CI and in staging | [Prepare shared data and a test scenario](#agent-test-environments), [deploy a tested image to a virtual machine](#agent-stage-delivery) and identify the version that handled the request. |
| Assign a long-running task to an agent | [Choose a suitable task](#agent-autonomy-fit), [set a verifiable goal](#agent-autonomy-coverage) and [limit runtime and permissions](#agent-autonomy-run). |
| Continue a long conversation with an agent | [Decide whether to compact the context](#agent-compact) and [check that the agent still knows the constraints](#agent-compact-check). |
| Practice fixing a bug with an agent | [Reproduce the lookup error for order A-17](#agent-first-observation), [record the requirements](#agent-spec-example) and [automate the check](#agent-script-parity). |
| Deliver a feature in small increments | [Pick one scenario](#agent-feature-milestones), [test it from the user’s perspective](#agent-order-criteria) and decide [whether to start the next increment](#agent-entropy-routine). |
| Keep up with a system that agents are changing rapidly | [Compare several changes](#agent-system-understanding), [update the component map](#agent-architecture-map) and [take inventory with agents](#agent-system-inventory). Decide [when to resume feature work](#agent-development-pace). |
| Recognize when a feature is good enough | [Define what “done” means](#agent-done-criteria), [weigh the benefit of another iteration](#agent-diminishing-returns) and [limit the number of attempts](#agent-iteration-budget). Add the [stopping rule to AGENTS.md](#agent-good-enough-rules). |
| Stabilize a change and preserve the architecture | [Find duplicate implementations of a rule](#agent-entropy-signals), [compare review findings](#agent-review-example) and [check that refactoring preserved the program’s behavior](#agent-entropy-refactor). |
| Prepare a growing project for its next feature | [Decide when to restructure the code](#agent-growth-timing), [choose module boundaries](#agent-growth-boundaries) and [estimate whether refactoring will pay off](#agent-growth-lab). If different teams release the components, [plan a phased migration](#agent-growth-migration). |
| Decide which changes to postpone | [Check whether the complexity is justified](#agent-complexity), [clarify commitments to existing clients](#agent-growth-legacy) and [set a condition for resuming development](#agent-pause). |
| Evaluate the value of an agent to the team | [Calculate the effort through acceptance](#agent-team-effort) and [check whether a colleague can continue without the chat history](#agent-human-handoff). |
| Organize AI use across a team | [Identify permitted data and tools](#agent-team-data), [assign responsibility](#agent-team-ownership) and [include verification time in estimates](#agent-team-deadlines). |
| Show your contribution to a project | [Compare a user’s request with their underlying goal](#agent-value-decisions) and [verify the impact of your decision](#agent-value-evidence). |
| Protect a fix with a regression test | [Introduce a known bug in a copy of the code](#agent-independent-verification), [add the missing test](#agent-regression-suite) and [check where the test gets its expected result](#agent-verifier-audit). |
| Review tests written by an agent | [Find checks that miss a bug](#agent-test-audit) and see what the agent changed in the tests. |
| Increase coverage with useful tests | [Read a coverage report](#agent-coverage-report), [find a bug despite 100% coverage](#agent-coverage-lab) and [choose a target for your project](#agent-coverage-target). |
| Arrange independent reviews | [Choose review perspectives and give agents the same revision](#agent-review-input), [compare findings on one example](#agent-review-example) and [verify the fixes before merging](#agent-review-decision). |
| Review a large change written by an agent | [Decide how closely to read the code](#agent-review-depth) and [test your own prediction on a new case](#agent-review-prediction). |
| Resume work in a new agent session | [Save the agent’s work log](#agent-work-journal), [repeat the last recorded check](#agent-resume-journal) and [return to the feature plan](#agent-next-milestone). |
| Switch models or agent clients | [Move checks from the client into the project](#agent-portable-workflow), [test the replacement and prepare a fallback](#agent-switch-trial). |

If you encounter an unfamiliar term, open the [concept map](#vi). Each term links to the section that explains it. Look up individual generation settings in the [decoding reference](#appendix-a).

For the exercise on looking up order A-17, you’ll need Python 3 and an empty directory. For the [prompt order experiment](#prompt-order-reproduction), you can prepare the data without a model and then start a local server.

Throughout the book, phrases like “the model knows” and “the model chooses” describe observable behavior for a given input. The prompt experiments use the original English instructions. Translating an instruction changes the experiment. If your application uses instructions in another language, repeat the comparison in that language on the same records.
