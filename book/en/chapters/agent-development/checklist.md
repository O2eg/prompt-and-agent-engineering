# Checklist for effective agentic development {#agent-practice-checklist}

!!! principle "Engineering principle"
    A repository can have an `AGENTS.md` file full of sensible rules that nobody follows. **Assess each practice using a recently completed task.** Look for a command, a recorded result or a review comment that shows where the team actually applied the rule.

Start with the last task you finished. For each practice, find evidence in a command, a code change or a recorded check. Before choosing “I use it regularly”, look at a few more recent tasks where the practice was relevant. Rate each one as <span data-rating="regular">I use it regularly</span>, <span data-rating="sometimes">I do it sometimes</span>, <span data-rating="next">Worth adopting</span> or <span data-rating="unneeded">Not needed yet</span>.

| What can I check on my own task? | Where to read more | My assessment |
| --- | --- | --- |
| **Choosing an approach.**{data-practice="agent-method-fit"} I separated the requirements from my proposed implementation. For a known bug, I had a failing example. For a disputed design, I can show which check supported or refuted my hypothesis. When a new feature needed approval, the stakeholder and I agreed on the behavior and recorded it with an example check in a Markdown specification in `md_specs/`. | [Choosing an approach](#agent-method-fit) · [Sample specification](#agent-spec-example) · [Checking your design decision](#agent-design-decision) | |
| **Starting work with an agent.**{data-practice="agent-repo-instructions"} A new agent found the project rules in `AGENTS.md` and used the startup instructions (for example, `S.md`) to find which files to read first. I could assign a task without retelling our earlier conversations. | [Project rules](#agent-repo-instructions) · [Starting instructions](#agent-session-warmup) | |
| **Environment and permissions.**{data-practice="agent-harness-design"} I know which command the agent can run to verify the change and which data it can access. For example, to investigate a CI failure I granted read access to a specific project’s log. Rerunning the build requires a separate decision. | [Project environment](#agent-harness-design) · [Permitted actions](#agent-action-permissions) | |
| **Context usage.**{data-practice="agent-context-window"} I can point to the files and log lines needed for the fix. On subsequent requests the agent gets the relevant excerpt and a path to the full log. After compaction I check the agent’s plan against the task constraints and the results of previous checks. | [Choosing what goes into context](#agent-context-window) · [Total token usage](#agent-context-cost) · [When to compact the conversation](#agent-compact) | |
| **Acceptance.**{data-practice="agent-order-criteria"} I tested the result the way a user would. For a bug fix, I have a test that fails before the change and passes afterward. | [Testing from the user’s perspective](#agent-order-criteria) · [Testing two versions](#agent-independent-verification) · [Reviewing the agent’s tests](#agent-test-audit) | |
| **Handoff.**{data-practice="agent-work-journal"} If the agent reaches its usage limit, another agent can find the exact revision, last command, result and next step in a Markdown log in `md_protocols/`. The log contains enough information to repeat the check. For an interrupted creation request the application has a key to reconcile the outcome with the service. | [Agent session log](#agent-work-journal) · [Resuming work](#agent-resume-journal) | |
| **Independent review.**{data-practice="agent-review-input"} For a risky change, an independent review agent investigated when a failure might occur (for example, a missing row at an API page boundary) and saved a Markdown report in `md_reviews/`. I can use it to reproduce the issue and verify the fix. | [Briefing a review agent](#agent-review-input) · [Finding two bugs in a lookup function](#agent-review-example) | |
| **Duplication.**{data-practice="agent-entropy-routine"} I checked where the modified rule (for example, an attachment size limit) was implemented. After refactoring I can show what now needs changing in only one place and which differences between modules remain. If we combined one-off scripts, I can show that the new suite still covers every original case. | [Finding duplication](#agent-entropy-signals) · [Turning one-off scripts into a harness](#agent-harness-growth) · [Checking module boundaries](#agent-growth-checks) | |
| **Readiness for the next increment.**{data-practice="agent-increment-readiness"} I tested the new scenario from input to result, reran earlier checks and verified that the agreed module still handles the data. For example, the upload service checks the size of every file even if the form has already checked it in the browser. | [When to stop](#agent-entropy-routine) · [Finding gaps in acceptance tests](#agent-independent-verification) | |
| **Repeatable procedures.**{data-practice="agent-skill-authoring"} For a check that needed fresh instructions every time, I wrote a skill in `SKILL.md`. In a new session without the previous chat history, the agent found the instructions and ran the check with the expected result. | [Writing a skill](#agent-skill-authoring) · [Measuring its benefits](#agent-workflow-eval) | |

**Before accepting a substantial change, see whether you can answer these questions in your own words.**

- What user problem does the change solve, and [what simpler alternative did we consider](#agent-complexity)?
- Where does the program [make the key decision](#agent-trace-behavior), and which clients depend on it?
- If I’ve raised this point in a review before, [how will the next agent find the right example and check the rule](#agent-rule-adoption)?
- Which [UI kit pattern](#agent-ui-brief) did we use for the new dialog? Did we compare the default, loading and input error states? Beyond screenshots, which [user actions](#agent-ui-review) did we test?
- What do I expect to happen [with a different dataset](#agent-review-prediction), and what result would disprove my prediction?
- How would a colleague [reproduce the issue without an agent](#agent-human-handoff)? What would they need from the repository?
- How long until [the first useful test result](#agent-cycle-timing)? What does the full suite cover, and [which version ran in staging](#agent-stage-delivery)?
- Which bug can the [test added to increase coverage](#agent-coverage-target) now catch? What happens if you introduce that bug deliberately in a copy of the program?
- What survives [an interrupted run](#agent-autonomy-run)? Under what condition would the agent stop and defer the decision to me?
- Which [examples from the documentation](#agent-docs) did we repeat on the release candidate?
- Which component now keeps [its own copy of the data](#agent-architecture-map), and how will that copy be updated after the user’s next edit?
- What would one more change achieve, and [when should the agent stop](#agent-iteration-budget)?
- Which parts of the change did I [read in detail](#agent-review-depth)? For which parts did I reproduce the generation process and test the behavior?
- [Who makes the release decision](#agent-team-ownership)? Which other actions require separate approval?
- Which [untested assumption could block the next task](#agent-pause), and how can we test it?

For your next task, choose one change that would prevent a specific delay or error. Suppose you reached your Codex usage limit and spent half an hour repeating the investigation with Claude Code. Start by improving the handoff log. Next time, see whether the new agent can repeat the last recorded check on the first attempt.

Consider separately [which decision you can now make on your own](#agent-independence) and [what your colleagues can do with the work you’ve left behind](#agent-value-evidence).

!!! result-check "How to verify the result"
    Repeat this assessment on the next similar task. Compare how often the developer had to redirect the agent and which errors the team caught before acceptance.
