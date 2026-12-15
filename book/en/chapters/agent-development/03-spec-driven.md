# Spec-driven development {#agent-spec}

!!! principle "Engineering principle"
    Ask two developers to “import the data” and one might reject a file with a single invalid row while the other imports every valid row. **Agree on what users should see in edge cases before implementation.** The implementing agent and an independent reviewer can then check the result against the same expectations.

In *spec-driven development* (SDD), the team maintains a written description of the requirements alongside the code. An agent starting a new conversation can read what the team agreed on, even if the discussion took place in another client. [GitHub Spec Kit](https://github.com/github/spec-kit) is one way to organize this workflow.

**What goes into a technical specification?** Start with who will use the feature and what they should be able to accomplish. Specify the inputs, expected result, errors and constraints. State what falls outside the scope of the task. For example, you could ship single-file import before adding automatic import of every file in a directory.

A functional requirement defines what the system must do. For an import that validates the entire file, you might specify “If even one row is invalid, the database must contain no new records.” A nonfunctional requirement specifies a measurable property. To define a fast import, specify the file size, environment, measurement and time limit. For example, in an agreed test environment, importing a reference file with 50,000 rows must take at most 30 seconds from the first read to confirmation of the database commit. The numbers illustrate how to make the agreement testable.

## A short specification for order lookup {#agent-spec-example}

In the [orders.py exercise](#agent-order-example), the operator needs to look up an order’s status in the selected store. Here’s what you might put in `md_specs/order-status.md`. The operator has access to both stores. Within each store, the normalized order number is unique.

| Rule | Acceptance example |
| --- | --- |
| Look up an order by store and order number | For A-17 the program prints “Ready for pickup” at Depot and “Shipped” at Passage. Both lookups return exit code 0. |
| Ignore case and leading or trailing spaces in the order number | The input `" a-17 "` matches A-17. The input `b-04` matches the stored number `" B-04 "`. |
| Restrict the search to the selected store | Only Depot has order B-04. At Passage we expect “Order not found” and exit code 1. |
| Leave order records unchanged | Whether the lookup finds an order or returns no match, the list must have exactly the same contents as before the call. |

**What should be left to the author’s discretion.** The requirement “considering the store and number” will still apply when transitioning from a list-based search to an index-based search. If there are no restrictions on how the data is stored in the specification, then the acceptance test should work with both implementations.

If two numbers are imported into one store, and these two numbers match after removing spaces and converting the characters to uppercase/lowercase, then the original condition of uniqueness will be violated. The rules for resolving such conflicts need to be agreed upon with the data owner. The choice of the first entry in the list would be a decision made by the developer.

!!! analogy "Everyday analogy"
    Imagine that you are ordering a wardrobe. The long coat should be able to hang freely, without touching the floor. During acceptance, it’s enough to simply hang the coat and check the gap between the coats. How to secure the rod will be decided by the carpenter.

!!! result-check "How to verify the result"
    Ask a colleague to predict the results based on the specifications. To ensure that there are no changes in the data, it’s not enough to simply recalculate the records. Also, compare their contents. [Data integrity check](#agent-acceptance-evidence) · [Where to store the specifications and results](#agent-project-records)

## Breaking a specification into testable steps {#agent-spec-to-change}

!!! principle "Engineering principle"
    If all requirements are only checked after the development is completed, there is a risk of incorrect understanding of the requirements. This can affect the behavior of the input form, the service code, and the testing processes. **Divide the work into results, each of which can be evaluated separately.** For each result, determine in advance what inputs are required and how the consequences of those actions can be understood.

A small, self-contained piece of functionality like this is called a **functional increment**. For a CSV importer, the first increment might be a preview. The user selects a file and sees the columns the importer recognized and a few rows of data. Even before anything is written to the database, the user can check whether the importer handled the encoding and delimiters correctly.

The second increment adds a save action to the import preview. Test both a valid file and one with an error in the last row. For each case, specify the expected database state and the message the user should see. Once the feature is implemented, link to the tests and the results for the current code revision.

Consider two of the four rules in the [order lookup specification](#agent-spec-example). Both stores have an order numbered A-17. First, compare the program’s output with the status on file at the selected store. Then compare every order record before and after the lookup. The program could return the right status and still change a record. Counting records would miss that change.

**If the requirements change.** Suppose the team decides to keep valid rows even when other rows fail validation. Use the same input file to illustrate both the old and new behavior. Agree on when to switch and update the specification, tests, upload form instructions and import documentation. Explain how to resubmit corrected rows without creating duplicates. Until the team decides, ask the agent to record the open question and work only on tasks that don’t depend on the answer.

!!! result-check "How to verify the result"
    Select one of the modified requirements. Follow the path from the example in the specification to the test command, and to the result for that version of the code that the command is supposed to produce. Check whether there are any tests that are still waiting for the previous behavior to be implemented.

## When to ask for a plan before the first edit {#agent-research-plan}

!!! principle "Engineering principle"
    If the desired function is not available in the application window, check whether the server supports it. For example, see if the server can report on the progress of the import process. **Ask the agent to first investigate the current data path and list all available operations.** This helps to identify the available implementations before creating a copy of them.

Imagine that the editor should be able to show the progress of imports. The agent suggests creating a task table and a new API. However, the scheduler already stores the number of rows that have been processed. Before choosing a solution, determine whether you can link the scheduler’s records with the current loading, and whether the counter is updated frequently enough.

> Study the code without making any changes. Follow the process of how the import is executed, from the form to the background task. Determine who stores the progress and who has already read it. Provide references to the functions, list the missing data, and propose a minimum plan with checks for each step. Indicate separately which conclusions are currently based on assumptions.

Keep the agreed plan alongside the requirements listed in the specification document. If the plan changes after the first review, indicate which observations made the previous steps unnecessary. For [local reproducible errors](#agent-first-run), it’s sufficient to perform just one test. For longer tasks, it’s useful to have a [path to the repository](#agent-session-warmup) and an [example of the execution plan](https://developers.openai.com/cookbook/articles/codex_exec_plans).

!!! result-check "How to verify the result"
    Open the handler specified by the agent. Make sure that it returns the progress of a specific task, rather than the entire queue. If it’s not possible to check this in the current environment, add the necessary startup method in the [project working environment](#agent-harness).

## Checking the task description before implementation {#agent-spec-challenge data-edition-fallback="agent-research-plan"}

!!! principle "Engineering principle"
    In the command “Load all records into memory and sort them”, the method of implementation has already been selected. **Separate the user’s goal from the proposed method of implementation. Ask the agent to test the most controversial point under the actual project constraints.** Sometimes, performing the command correctly can make the function unusable for the user.

**When to request objections.** A critical analysis is particularly useful when the task requires changing the overall data structure, adding new services, processing all the data in one go, or copying a function from a neighboring module. For local modifications for known reasons, it’s sufficient to check whether the solution eliminates those reasons.

**What to do after an objection.** If you have repeated the “sort in memory” command, and the agent agrees, then the available memory for the process has not increased. Before finalizing the sorting method in the specification, [find out what has changed in the calculations](#agent-design-decision). It’s possible that the developer is aware of the new memory limit, while the agent has examined the configuration of the previous environment.

**How to evaluate an agent’s argument**

1. Formulate the observed results independently of the implementation details. Keep any necessary constraints, such as working without a network connection. Ask the author about the requirements that led to the chosen method of implementation.
2. Provide a specific case in which the solution violates one of the constraints. Separate the known facts, estimates, and unknown quantities. If the unknown value is critical, start by measuring it.
3. Compare the proposed options based on the same set of data. If the simpler option achieves the goal with lower costs, note under what conditions it becomes unsuitable. If the requirements are not compatible, then it’s up to the person responsible for the product to decide which option needs to be changed.

**Example from an event export service.** The user wants the most recent events first in the exported file. The developer’s original proposal was to sort the records in the export process’s memory. Suppose the largest dataset requires holding two million records of 400 bytes each in memory at once. That’s 800 million bytes, about 763 MiB (one MiB is 1,048,576 bytes). The process limit is 512 MiB. The records alone exceed the limit before we account for the application’s own memory use.

Here is an example of **what to ask the agent before the first edit**.

> The goal is to export all events for the selected period, from the newest to the oldest. I suggested sorting the data during the export process. Check the code and configuration to see if the data will fit into memory. Show how the same order is used in the history screen. Compare my approach with the approach that uses already sorted data in parts. Indicate the source of the numbers and how to verify the output. If no conflicts were found, then write down that information. Do not change the code yet.

Suppose the request to display the history is already sorting the events on the database side. However, it only returns the first 100 rows of events. For exporting, you can reuse the sorting rule. If you copy the request along with the restrictions, only the first 100 events will be included in the file. Also, specify the order in case two events have the same time. For example, the command can agree on sorting by the unique number within one second.

**Example of a rule for `AGENTS.md`** (the file containing instructions for the agent in the repository).

```markdown
If the proposed approach violates a project constraint, flag the conflict
before implementation. Identify the requirement, point to the code or
configuration, and give an example that exposes the issue. Suggest a
simpler alternative and a way to test it. Refer any changes to the
requirements to the developer. If permission to delete or overwrite
data is unclear, pause that operation and ask for clarification.
```

!!! result-check "How to verify the result"
    Check the two risks separately. On event number 101, including those with the same time, compare the composition and order of the exports with the expected results. For a larger set of measurements, measure the peak memory usage of the entire process within the limit of 512 MB. Even if the database returns only one row at a time, the export library may still store the entire file before sending it.
