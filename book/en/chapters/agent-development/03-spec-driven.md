# Spec-driven development {#agent-spec}

“Find the order by number” is enough for someone standing behind the counter. They already know which store they are in. A service may have no such context. In *spec-driven development* (SDD), the team writes down important decisions before implementation and keeps them with examples that can be checked. [A workflow from GitHub Spec Kit](https://github.com/github/spec-kit)

## A one-page specification {#agent-spec-example}

**Goal.** An operator selects a store they can access, enters the number from a customer’s message, and sees the order’s status at that store. The team has agreed that an order number is unique within a store after trimming surrounding whitespace and normalizing case.

| Rule | Acceptance example |
| --- | --- |
| The store is part of the lookup | For A-17, North returns “Ready for pickup” and South returns “Shipped.” |
| Case and surrounding spaces do not affect the result | At North, `" a-17 "` finds A-17, and `b-04` finds the stored number `" B-04 "`. |
| A miss ends the search in the selected store | If only North has B-04, a South operator sees “Order not found.” |
| Viewing the status leaves orders unchanged | Copy the records, perform a lookup, and compare the entire list with the copy. Try both a hit and a miss. |

Distinguish the rule from the implementation decision. “The store is part of the lookup” applies to an in-memory list and to a SQL query. Three orders in a list are enough for the first exercise. In production, deciding which stores an operator may select is an access-control question. The [local example](#agent-order-example) assumes access to both stores. [Checking that records survive unchanged](#agent-acceptance-evidence)

!!! analogy "Everyday analogy"
    When you order a wardrobe, you specify that a long coat must fit under the rail. The carpenter chooses how to mount the rail. Similarly, specify whose order status the operator will receive and leave the storage design to the developer.

## From specification to change {#agent-spec-to-change}

1. Start with one end-to-end scenario, then extend it. Follow one request from the operator’s command through to the status. Add the same number at the other store. This second example exposes a defect that the first example misses.
2. Write down who supplies the store code, which function looks up the order, and how the caller handles a miss. These three questions help you see whether everyone understands the interface.
3. Tie each rule to something you can observe. Read the status in the response. To check a miss, use a number known to exist only at the neighboring store. Write down expected results before running the checks.
4. If a test expects an automatic search in the neighboring store, revisit the agreement with support. If the owner changed the rule, update the specification, example, and check together. If the rule still stands, correct whichever test or line of code contradicts it.

When a rule permits two outcomes, keep the example and ask the data owner to decide. For example, `a-17` and `A-17` at the same store produce the same normalized key. Until the owner decides how to handle duplicates, neither row is a reliable reference. Next, [prepare the agent’s working environment](#agent-harness).
