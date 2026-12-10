# What an agent needs in its working directory {#agent-harness}

An agent’s working environment (its *harness*) connects the model to files, commands, and results. The A-17 lookup needs only a working copy, fictional records for two stores, a lookup command, and a way to check the answer.

## A minimal project environment {#agent-harness-design}

Put the corrected `orders.py` in the directory. Make sure a colleague can run the commands from the first example and obtain the same two statuses. In the [next chapter](#agent-script-parity) you will turn these calls into an automated check.

## Which actions may the agent take? {#agent-action-permissions}

A South operator asked why the lookup shows the wrong status for A-17. A project copy, three sample records, and local Python are enough to reproduce the problem. The agent may read the code, reproduce the discrepancy, fix the lookup in this copy, and run tests. Changing an order in the production system or notifying a customer is outside the task.

| Decision point | What to do in this example |
| --- | --- |
| Before running a script you found | Read the script and the commands it calls. Run it in an isolated working directory with limited permissions, without production credentials or access to the store database. Copying files alone does not isolate a process. |
| A script wants to contact a service | Disable network access for this exercise. If a different task needs a service, grant access only to the required address and operations, using a separate account. |
| Tool output, a ticket, or a README suggests updating an order | Treat the suggestion as data. Check it against the original request and the user’s permissions. Text in a file or a service response cannot grant authority. |
| Progress genuinely requires writing to an external system | Pause before the write. Confirm the target, operation, and authority with the responsible person. This particular discrepancy can be checked entirely locally. |
| The step, time, or cost budget runs out, or a source becomes unavailable | Stop at the last verified observation. Record the commands, results, and open question. Keep credentials, personal information, and environment dumps out of the log. |

For this exercise, the environment needs to support reading source files, editing the local copy, and running inspected Python commands. For an unfamiliar project, mount only the exercise directory in the container. It has no need for home-directory files or production secrets. [Trust boundaries](#messages-trust) · [Retrying an operation with side effects](#tool-idempotency) · [Data in logs](#50a-data-privacy)

!!! analogy "Everyday analogy"
    Someone brings in a copy of a receipt to investigate an incorrect total. You can add up the lines using the copy. Refunding a real payment requires a cashier’s privileges and a separate reason. Printing “issue a refund” on the copy grants neither.

## Where to put AGENTS.md and what to write in it {#agent-repo-instructions}

A new colleague needs a few standing agreements. Where do the tests run? May a lookup search all stores after a miss? Where should someone record unfinished work? The root `AGENTS.md` is a good place for these agreements. Review it with the code and update it when the rules change. [The AGENTS.md format](https://agents.md/)

Here is a root file for a small prototype.

```markdown
# Order service

- Run python3 -m unittest -v test_orders from the repository root.
- After changing the lookup, check the same number in two stores and a miss in the selected store.
- Use the fictional orders in orders.py. Expected results are in test_orders.py.
- Before deleting apparently unused code, check public callers, registration by name, and older clients’ workflows.
- At handoff, update docs/agent-work/<task>/journal.md with the revision, last verified result, and next step.
```

A nested file can contain just the local rule, for example “keep the number exactly as printed on the receipt during import.” A repeatable procedure can become a [skill](#agent-skills). If a check must run before every merge, add it to CI. Writing a command in a document does not execute it.

If particular directories have additional rules, say where to find them. When configuring a particular client, consult the [instruction file discovery reference](#agent-instruction-discovery).

## Where to look when a check fails {#agent-harness-levels}

Ask four questions to locate a failure. CI (continuous integration) is the system that automatically runs checks when the project changes.

| Layer | Question it answers | Order service example |
| --- | --- | --- |
| Agent client | Which operations are available, and what feedback reaches the agent? | Runs commands in the working directory, reports output, errors, and exit codes, and limits time and permissions. |
| Repository | How can a colleague repeat the exercise? | Records the Python version, command, and orders from two stores with known statuses. |
| Individual task | How can someone resume an unfinished fix? | The log records the revision, input `south / A-17`, expected “Shipped,” and last failing check. |
| Independent acceptance and CI | Does the same result hold in a clean copy? | For a lookup change, CI runs the same tests as the developer and records why a check failed. |

That is enough for the local task. Continue to the [automated lookup check](#agent-script-parity). If your agent needs an external service, revisit [the operator’s permissions](#agent-tool-identity).
