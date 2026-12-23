# Preparing a repository for an agent {#agent-harness}

!!! principle "Engineering principle"
    Suppose the tests pass on a developer’s machine. In a fresh checkout, the agent lacks a configuration file, a running service and an environment variable. **Make it possible to set up the environment, run the checks and interpret the results using the repository alone.** A new session can then start without relying on what the author happened to configure in a terminal.

The working environment of the agent (*harness*) connects the model with the tools and the results of their operations. The agent client sends instructions to the model, provides access to available commands, requests permissions, and returns the results. From the project’s perspective, you determine where to find the code, how to build the application, on what data it should be tested, and how to distinguish between successes and failures.

!!! use-cases "When this helps"
    - Prepare a clean checkout for its first round of checks.
    - Find out why tests pass for a developer while the agent stops before running a single test.
    - Let an agent reproduce a bug with sample data and no production database access.

```{.text .ascii-diagram role="img" aria-label="The client passes the task, rules and selected skill to the model. Tools provide limited access to files and commands."}
Task       Project rules         Selected skill
   |              |                    |
   +--------------+--------------------+
                  v
Model <-------> Client <---------- results
                  |                    ^
                  v                    |
           Permission check            |
                  |                    |
                  v                    |
                Tools -----------------+
              /      \
       Project files  Test runs
```

## What an agent needs to run checks in a repository {#agent-harness-design}

It’s convenient to start with one of the changes that the command often needs to check. For example, developers of the diagram editor regularly change the way they import files. To reproduce an import error, the agent needs to know the version of the execution environment, the way dependencies are installed, the path to the example file, and the command to run it. To evaluate the correction, the agent also needs to know the expected result (for example, after opening the file, there should still be three nodes and two connections between them).

| What to prepare | What problem it solves |
| --- | --- |
| The fixed versions of the dependencies, along with the verified installation command. | In a clean copy of the project, the agent replicates the environment in which the developer works. |
| An example of a configuration without any secrets, describing the required services. | The agent can distinguish between an inaccessible database and a defect in the application itself. |
| A small dataset with a known result | The verification does not depend on what remains from yesterday’s execution. |
| Commands for a single test, [verification of affected components](#agent-affected-tests), and the complete set of commands | The agent quickly checks the hypothesis. Then, it looks for any side effects in the neighboring functions and in the entire system. |
| A short summary and a link to the full log | For the next step, it’s sufficient to have the name of the check, along with the expected and actual results. |

In a small project, this information can be stored in a single file. Compare [the source code](#agent-order-example), [the manual reproduction](#agent-first-run), and [the test execution](#agent-script-parity) from the practical section. In a command-line project, it’s useful to repeat the same process in a clean working copy, with the necessary permissions for the agent.

!!! result-check "How to verify the result"
    Start a fresh conversation with the agent. Give it only the repository path and the name of the feature to check. If you have to supply a file, start a service or explain what success looks like, work out where the project should document that information.

## Which actions an agent may perform {#agent-action-permissions}

!!! principle "Engineering principle"
    Depending on the environment, the same command can connect to a local database or access real user data in production. **Restrict access through the runtime configuration and account permissions.** Written instructions guide the agent’s choices but cannot prevent a program from connecting to another service.

It’s convenient to separate research, modification, and release into separate steps. For research purposes, the agent only needs to read the source code and anonymous logs. To implement the changes, the agent needs to write the changes to a working copy and run the tests. Publishing the package or applying the migration to the overall database is separate operations with their own consequences and responsibilities.

Before running integration tests, check how the command gets the service URL and credentials. A variable in the developer’s shell can override the address in a test configuration file. Include the environment name in the test report. Use isolated storage and test data that you can restore. Keep credentials out of the report.

Before running an unfamiliar script for the first time, check what commands it executes. For example, the command used to prepare test data might clean up tables before loading examples. If the script is going to modify the overall database, stop the execution, determine the connection address, and create an isolated copy of the database. Having the right to run the test and the ability to change the overall data are two different situations that require different approaches.

Instructions that are included in the text from another file or the output of a tool do not grant the agent any new powers. If the session is interrupted, the currently running program can continue to operate. Before repeating the process, you need to determine what actions have already been taken. [Trust in messages](#messages-trust) · [Protection against repeated execution](#tool-idempotency) · [Data confidentiality](#50a-data-privacy) · [Resumption of operations](#agent-resume-journal)

!!! result-check "How to verify the result"
    In the test environment, check two scenarios. The agent can create a temporary project in the allocated space. However, attempts to modify any individual protected test project are rejected by the service itself. If the second request was only interrupted by the instructions in the dialog box, then the service’s permissions have not yet been verified.

## Where to put AGENTS.md and which rules to include {#agent-repo-instructions}

!!! principle "Engineering principle"
    Imagine an agent choosing a build procedure from scratch and writing yet another settings reader in every new session. **Record durable decisions that affect more than one task in the project instructions.** Include a correct invocation and a check that detects a violation.

In the `AGENTS.md` file, it’s convenient to describe the structure of the repository, general restrictions, and standard commands. Instructions that pertain only to one package can be placed closer to the code of that package, provided that the agent client supports such a structure. Check [how the client identifies instruction files](#agent-instruction-discovery). [Assigning responsibilities to AGENTS.md](https://agents.md/)

If the same comments are repeated in the reviews, [ask the agent to extract the rule from the verified implementations](#agent-reusable-rules). For example, figure out why importers use a common format for processing files, and what errors will occur if the preview window starts to process the file on its own.

Here’s a snippet for a sample project in Python. The names of the directories and commands are related to this example.

```markdown
# Diagram editor

- Run checks from the project root in the project's virtual environment.
- Read settings through config.load_settings(). tests/test_config.py
  checks that command-line arguments override environment variables.
- Use the shared format parser in src/importers/ for importers.
  The UI must not parse the file again.
- Before writing a temporary script, look for an existing scenario
  in tests/ or tools/.
- Check imports with python3 -m unittest -v tests.test_import
- Before handoff, run python3 -m unittest discover -s tests -v
- If the command changes, update the documentation in the same patch.
- Report changed files, commands, results, and skipped cases.
```

In `src/importers/AGENTS.md`, you can specify the rules for one package. For example, “When adding a file in a certain format, place one valid file and one corrupted file in `tests/fixtures/import/`. Make sure that after the editor rejects the file, the original document remains intact.” Such instructions are necessary for the developer who is responsible for importing files. Editing the color of the button will only confuse the agent.

If the agent consistently regards your hypothesis as a mandatory requirement, then add [the rule for checking constraints before implementation](#agent-spec-challenge). Specify [what to do in case the request is repeated](#agent-design-evidence). For example, if you request a re-analysis of the file in the code for the import window, you should remind the agent to perform a unified analysis in `src/importers/`. Also, determine which data is missing, so that it can be displayed in the window.

!!! distinction "Commonly confused terms"
    - A **project rule in `AGENTS.md`** sets a requirement for a repository or package. For example, all importers in an editor must use the shared parser.
    - An **[agent skill](#agent-skills)** describes a procedure for a specific task. When adding a format, the agent might prepare a corrupt file, verify that reading fails and compare the open document before and after the import attempt.

If a page of data setup applies only to import checks, link to that procedure from the project rules. Run mandatory pre-merge checks in CI. When a project script already defines the command, refer to it. Independently maintained copies drift apart.

!!! result-check "How to verify the result"
    Ask the agent in the new dialog to specify the command for checking the import process, and to find the corrupted file. Compare the results when running from the root directory and from the importer’s directory. In the practice exercise, you can also check whether the agent has found the [replay command](#agent-first-run) and the [test execution command](#agent-script-parity).

## Project structure and the artifacts an agent produces {#agent-project-records}

!!! principle "Engineering principle"
    In the correspondence between the developer and the agent, it’s easy to confuse the requirements, the results of the implementation, and the opinions of the reviewer. **Divide the documents according to the questions they address and how long they remain relevant.** This way, after the person in charge changes, it will be clear which agreements need to be reviewed and which versions have already been reviewed.

Here is one possible repository layout. This part of the book uses the names `md_specs`, `md_protocols` and `md_reviews` by convention. If your project already has an issue tracker, documentation and CI reports, you can keep the same information there and link the records together.

```text
project/
  AGENTS.md                  standing project rules
  S.md                       instructions for starting a new session
  src/                       source code
  tests/                     automated checks
  tools/
    api_harness/             API calls and data setup
    ui_harness/              UI actions
    diagnostics/             log collection and diagnostics
  docs/
    architecture/            module boundaries and dependencies
    decisions/               rationale for key decisions
  md_specs/                  change specifications
  md_protocols/              actions taken and results
  md_reviews/                independent findings and decisions
  .agents/skills/            skills for compatible clients
```

At the beginning of working on a small library, it’s sufficient to have the source code, test cases, and instructions for running the application. A separate directory for tools is useful when several tasks require the same preparation. It’s also important to have a document describing the architectural solution, so that people can understand why the team chose a certain alternative over an obvious one. For example, you need to explain why the file format is versioned regardless of the application.

**How to link documents related to the same task.** Suppose a team is responsible for fixing corrupted diagrams that were imported. A single identifier, `diagram-import`, is used to link the documents together. The time at which the session starts, in UTC, helps to distinguish between different attempts at fixing the diagrams.

| Who writes it and when | Example file | What the next engineer looks for |
| --- | --- | --- |
| The developer and agent before implementation | `md_specs/diagram-import.md` | The requirement to keep the document open in case of a reading error |
| The implementing agent as it works | `md_protocols/20261210T092000Z-diagram-import.md` | The version, the file with errors, the command, and the actual result |
| An independent review agent after the change | `md_reviews/20261210T113000Z-diagram-import.md` | The situation where unsaved revisions were lost, and the way to fix this error |

Link to the requirements from the work log and the review. After acceptance, add links from the specification to the tests, work log and follow-up review. If two agents work in parallel, include the agent’s role or ID in each filename.

**How to maintain the relevance of the documentation.** In the import specifications, store the current rules for handling damaged files. In the protocol, indicate which file was loaded, which revisions were checked, and what response was received. In the review report, keep an example of the defect that was identified. If the requirements have changed, update the specifications and save the results of previous checks with the version number. [When and how to compare the documentation with the code](#agent-docs)

!!! analogy "Everyday analogy"
    The recipe describes how to prepare the dish. The entry from yesterday indicates that the crust burned at the specified temperature. If the recipe is changed later on and the entry is erased, it will be difficult to understand why the temperature was lowered.

```{.text .ascii-diagram role="img" aria-label="The specification defines the expected result. The implementing agent records what actually happened. An independent reviewer checks the result."}
Specification ----> Expected behavior -------+
                                             v
                                          Compare
                                             ^
Code and data ----> Test log ----------------+
                                             |
                                             v
                                       Review decision
```

!!! result-check "How to verify the result"
    Open the last task that was accepted. Find the requirement, the code version, the actual result, and the solution to the reviewer’s comments. If you need to search through old chats to find this information, add the missing link.

## How to bring an agent up to speed in a new session with S.md {#agent-session-warmup}

!!! principle "Engineering principle"
    Asking an agent to “read the entire project” often produces a long tour of the directory tree. **Give the agent a specific question to investigate and limit the scope to one operation.** A useful first report traces that operation from entry point to outcome and names the files worth opening next.

**`S.md` is short for `START.md`.** The `S` stands for *Start*. In this example, the team keeps a reusable startup prompt in this file. The filename is a team convention. Give the agent the path explicitly, since the name alone does not guarantee that the client will load it.

**How this saves time in a new session.** Put `S.md` at the repository root and use it to describe how to explore the code. Then you can start each session with the file path and a question about the current task. The agent can locate the relevant code quickly, and you can skip repeating where to find the rules, implementation and tests.

Here is a sample `S.md` for a read-only walkthrough.

```markdown
# Getting to know the project

Work in read-only mode. Check `AGENTS.md` and the source revision.
Find the requirements in `md_specs/` for the operation in my message.
Trace that operation from entry point to outcome in `src/`.
If several implementations exist, show which one actually runs.
Compare the call path with the design in `docs/architecture/`.
Find a test for this operation in `tests/` and tell me how to run it.
Post a short Markdown summary in the chat with links to the files.
Separate verified facts from assumptions and list open questions.
Leave the files unchanged. Wait for a request to edit them.
```

Suppose you start a new chat to investigate a diagram import failure. Your first message could be as short as this.

> Read `S.md` at the project root. Trace what happens when someone imports a damaged diagram. Where does the code decide whether to keep the current document open if it cannot read the file?

Keep standing project rules in `AGENTS.md` and the steps for exploring the code in `S.md`. If you are resuming work, also give the agent the path to the [latest session log](#agent-work-journal) so it can see what was checked and on which revision.

If you plan to add a dialog, ask the agent to find [an existing dialog with the same user actions](#agent-ui-brief), the shared template and an example of a validation error. A component list alone cannot tell the agent how the team arranges buttons or where keyboard focus goes after validation fails.

!!! result-check "How to verify the result"
    Choose one statement from the agent’s report and open the specified file. Can it be seen from the call that the application is indeed using the found module? In the repository, both the old and new implementations can exist at the same time.

## Finding out why an agent's tests failed {#agent-harness-levels}

!!! principle "Engineering principle"
    The same result of “tests failed” can mean that the tests were not even run at all. **Identify the first step where the observed result differs from the expected result.** This helps us determine what needs to be corrected: the environment, the instructions, or the implementation itself.

| What the log shows | Where to start investigating |
| --- | --- |
| The client gave the agent no way to run the command | Available client tools and permissions in this session |
| The agent selected the right command, but the program was not found | Working directory, environment, installed version and dependencies |
| The program ran but found no tests | Test suite path, test names and discovery settings |
| The agent skips the same required step in each new session | Where instructions are stored, which files they apply to and whether they conflict |
| A test passes locally but fails in CI | Code revision, [initial state of the test data](#agent-test-environments), environment variables, execution order and platform differences |

!!! result-check "How to verify the result"
    Repeat the safe command manually in the same directory and with the same permissions. If the results differ, compare the actual arguments and the environment. If they match, save a minimal reproducible example for diagnosis purposes.

## Measuring the impact of a change to project rules or an agent skill {#agent-workflow-eval}

!!! principle "Engineering principle"
    A successful correction after updating `AGENTS.md` might just be a coincidence. **Compare both versions of the instructions on the same tasks, and judge the results based on one criterion alone.** Multiple attempts will help determine whether the results are due to a coincidence or not.

Suppose the team introduces a rule requiring agents to test a corrupt file after changing the importer. Include three tasks in the comparison. Reproduce the original import failure, handle a valid file in an uncommon encoding and edit the help text. The third task reveals whether the rule triggers an expensive check even for a documentation-only change.

Run each task several times with the old and new `AGENTS.md`. Start each attempt with a fresh agent session, no history from earlier attempts and a separate checkout of the original project revision. Keep the model, permissions, tools and limits fixed. You can compare other changes the same way. If you change both the client and the model, the result applies to the whole configuration. When [testing a different client](#agent-switch-trial), include tasks where the agent must stop and ask an engineer for a decision. To isolate the effect of a rule, repeat the comparison with the same client and model.

Save the comparison in a Markdown format, for example, `md_protocols/20261210T140000Z-harness-eval-codex.md`. For each task, record how many attempts it took for the acceptance process to complete, how many times you had to intervene, and how much time it took overall, including all attempts, including those that were unsuccessful. If the import is more reliable, and the agent now spends more time on unnecessary runs when editing the reference, specify when this rule applies. Repeat the comparison for the tasks that you didn’t manage to complete. [Evaluation of the agent’s working process](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)

!!! result-check "How to verify the result"
    For each task, compare the results of the agents with the old and new `AGENTS.md` files. How often did the solutions go through acceptance processes? How many times was human intervention involved, and how much did all these attempts cost? If the results worsened, find in the logs which actions have changed as a result.

In addition to the costs of invoking the model, compare [the total costs of the entire team up to the acceptance stage](#agent-team-effort). After that, you can [convert manual verification into testing](#agent-script-parity), and [build tools for the project from individual scripts](#agent-harness-growth). For integrations, separately discuss [the permissions required when invoking the service](#agent-tool-identity).

## Measuring team effort from task assignment to acceptance {#agent-team-effort data-edition-fallback="agent-workflow-eval"}

!!! principle "Engineering principle"
    Suppose the agent prepared the edits within an hour, but the tester returned them to the developer three times. **Compare the total time spent by all participants until they reached the same point of acceptance.** Then, you can see at which stage the work stopped and where it reappeared among the colleagues.

Suppose the team has compared two ways of refining the importer. In both cases, “ready” means that the loading process occurs using the agreed files, errors are indicated to the user, and the review is completed. The table shows the conditional costs in person-hours. Each stage of work is counted only once.

| Team activity | Previous workflow | With an agent |
| --- | ---: | ---: |
| Investigating the task and preparing data | 1 | 1 |
| Initial implementation before review | 5 | 1 |
| Review, including follow-up reviews | 1 | 3 |
| Testing, including manual reruns of the process | 1 | 2 |
| Rework after review | 1 | 4 |
| **Through acceptance** | **9** | **11** |

In the example from the table, the developer saved four hours on the first implementation. For the reviews, testing, and refinement stages, the team spent an additional `(3 − 1) + (2 − 1) + (4 − 1) = 6` person-hours. In total, it took two more person-hours to complete one task. It’s not possible to determine the exact reason for this difference in time spent on each pair of tasks.

**How to compare series of tasks.** Divide the total person-hours spent on the entire series by the number of tasks completed. Also include any attempts that had to be abandoned. For example, for five comparable tasks, the team spent 40 person-hours. Four of these tasks were completed, while the fifth task was abandoned. It took 10 person-hours to complete one task that was completed. If no tasks were completed at all, indicate the costs involved and the reason for the abandonment. The average cannot be calculated in this case.

**How to measure yourself.** Take several similar tasks of the same type and set the acceptance criteria in advance. For each task, record the number of returns and the reasons for them. For example, if you encountered an error in the last line on both occasions, include such files in the import process before submitting them for review. Compare the results of the next series of tasks. Make sure that in both series, the amount of work and the risk of errors are comparable. If the second series consists mainly of minor corrections, compare those corrections separately.

**Track three quantities separately.** Two developers investigating a problem together for one hour put in two person-hours of work. Only one hour elapses. An hour of unattended tests may delay a release without adding any person-hours. Record model calls and computing costs in monetary terms. After release, compare the number of regressions and time spent fixing them over equal observation periods, such as two weeks. Flag any tasks that haven’t yet completed that period.

!!! result-check "How to verify the result"
    Suppose the new automatic verification process has been implemented. This process reduced the number of corrections required from four people-hours to just one person-hour. The rest of the rows in the table remain unchanged. So, there are now 8 person-hours spent on this process, compared to the original 9 person-hours. To evaluate the cost-effectiveness of this verification process, you need to consider the time spent on creating and maintaining it separately.
