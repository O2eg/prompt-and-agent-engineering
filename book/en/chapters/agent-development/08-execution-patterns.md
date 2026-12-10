# Handing off unfinished work {#agent-execution}

Anna is fixing the lookup today. Boris will pick it up tomorrow. Their conversation might be unavailable, so keep what the next person needs alongside the code.

## What the next person needs {#agent-handoff}

Record the goal, file revision, input you tested, what you expected, and what actually happened. Finish with the first open question. If the working copy differs from the commit, hand over the uncommitted changes too.

## One log per task {#agent-work-journal}

The team keeps its log at `docs/agent-work/order-status/journal.md`. Here is that file after two shifts. The revision, names, and times are illustrative. At the end of the first shift, it contained only Anna’s entry.

```markdown
# Order status in the selected store

Goal: south / A-17 returns “Shipped”; north / A-17 returns “Ready for pickup”.
Working copy: branch order-status based on 7a2c19b, [service](../../../orders.py).
State after the second shift: local command fixed and verified.

## Anna · December 10, 10:15 +03:00
The working copy I am handing over includes a change to orders.py. Running python3 orders.py --store south --number A-17
printed “Ready for pickup” and exited with code 0. South’s records say “Shipped.”
North returns the correct answer. Next step: check the store condition in find_status.

## Boris · December 10, 11:00 +03:00
Repeated Anna’s query in the same copy and reproduced the failure. Restored the store comparison.
Now south / A-17 → “Shipped” and north / A-17 → “Ready for pickup.” Both exit with code 0.
python3 -m unittest -v test_orders passed all four checks. The web form was outside this task.
```

## Resuming work {#agent-resume-journal}

Verify the branch and file changes (`git status --short --branch` and `git rev-parse --short HEAD` in a Git project). Repeat the command from the last unfinished entry. If the result has changed, record the new observation. Append an entry with the actual result and update the current state, keeping the history.

A status read can be repeated. If a response was lost after **creating** a ticket, first determine whether the service accepted the request. [Recovering from a lost response](#agent-recovery)

!!! analogy "Everyday analogy"
    A mechanic starting a shift sees “brake rubs against rim” in the log. They spin the wheel on that particular bicycle first. A colleague may have straightened the rim since writing the note. After the repair, the mechanic adds “wheel spins freely, brake engages when squeezed.” Boris follows the same sequence: reproduce the request on the revision he received, make the fix, and record the result afterward.

Next, see [how to maintain the lookup when it acquires a second caller](#agent-code-entropy).
