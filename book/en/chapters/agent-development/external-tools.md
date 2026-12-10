# When an agent uses an external service {#agent-external-tools}

In our example `orders.py`, the operator can see both stores’ orders. For the first section, all you need is the distinction between a user and a service. To compare tools, use a working copy of `orders.py`. Connecting a real service raises two separate questions. [Which stores may the operator access?](#agent-tool-identity) [Which lookup tool fits the task?](#agent-tool-evals)

## How the service decides whose order can be read {#agent-tool-identity}

Extend the example. An operator signs in, and the application receives their list of permitted stores from an access service. A South operator asks for A-17. The agent proposes `find_order(store="south", number="A-17")`. If the arguments say `north` instead, whose authority will govern the request?

```text
operator → application establishes identity and permitted stores
model    → proposes a tool name and arguments
           tool handler checks the store and requested action
           ├─ allowed → call the order service with read access
           └─ denied  → refuse without disclosing the other store’s order
```

One design puts a trusted broker between the working environment and the service. It takes the user’s identity from an authenticated session, stores or obtains service credentials outside the process that runs agent-suggested scripts, and permits the connection to the required service. The receiving service verifies the token’s audience and allowed operations. With OAuth in MCP, the token is bound to the receiving server. A downstream API call needs credentials valid for that API. The log needs only an operation ID and the access decision. [MCP authorization](https://modelcontextprotocol.io/specification/latest/basic/authorization)

**Acceptance checks using test data.** For an operator with access only to South, try three requests. `south / A-17` should return “Shipped.” `north / A-17` should be denied before any details of that order are returned. Trying to change the status with read-only access should also be denied, leaving the record intact. These checks cover the account integration. In our local `orders.py`, the operator has access to both stores.

!!! analogy "Everyday analogy"
    At a parcel counter, an employee can open the lockers assigned to their shift. A visitor gives a parcel number, but the employee still needs permission to open the locker. The number helps locate the parcel. The permission determines whether it can be handed over. An order number and an operator’s authority have similarly different roles in a tool request.

## Comparing two lookup tools {#agent-tool-evals}

Having established which rows may be read, consider how easily the agent can use them. The operator needs the status of one number. You could offer `list_orders`, which returns one row at a time from the chosen store and a pointer to the next page. Or offer `find_order`, which also takes an order number. Both are read-only and restricted to a permitted store. Which interface is better for this task?

Save `compare_tools.py` next to the working `orders.py`. It simulates tool responses locally. With a page size of one, pagination is visible even on three records. The script shows what an agent would receive if it scanned pages until finding a match or reaching the last page.

```python
from orders import ORDERS, find_status, number_key


def list_orders(store, offset):
    rows = [(number, status) for shop, number, status in ORDERS if shop == store]
    page = rows[offset:offset + 1]
    next_page = offset + 1 if offset + 1 < len(rows) else None
    return page, next_page


def find_order(store, number):
    return find_status(ORDERS, store, number)


def scan(store, number):
    offset = 0
    calls = 0
    while offset is not None:
        page, offset = list_orders(store, offset)
        calls += 1
        for raw_number, status in page:
            if number_key(raw_number) == number_key(number):
                return status, calls
    return None, calls


for shop, number in [("north", "b-04"), ("south", "B-04"), ("south", " a-17 ")]:
    status, calls = scan(shop, number)
    direct = find_order(shop, number)
    print(shop, repr(number), (status, calls), (direct, 1))
```

Run `python3 compare_tools.py`. The first tuple shows the list-based answer and call count. The second shows the same measures for a direct lookup.

| Query | Expected answer | `list_orders` calls | `find_order` calls |
| --- | --- | ---: | ---: |
| `north / b-04` | Being packed | 2 | 1 |
| `south / B-04` | Order absent (`None`) | 1 | 1 |
| `south / ' a-17 '` | Shipped | 1 | 1 |

**What did we measure?** Both tools produce three correct answers. In the first scenario, the list shows A-17 even though the task concerns another order. To establish a miss, the list must be read through the last page. Vary the page size and number of records in a copy: call count and irrelevant data volume can change in different directions.

**What needs an actual agent?** Fix the model, starting context, permissions, expected results, and budget. Give one set of runs only the list tool and the other only direct lookup. Use the same requests, including a missing order and a request without a store that needs clarification. Record the fraction of correct outcomes, calls and retries, actual input and output tokens from model usage, and time to an accepted answer. The script measures tool calls alone. Test alternate tool descriptions on fresh requests. Two paths can both be acceptable if they return the right answer within the user’s permissions. [Examples of tool evaluation](https://www.anthropic.com/research/writing-tools-for-agents)

!!! analogy "Everyday analogy"
    In a coatroom, you can read the inventory one page at a time or ask which hook holds the coat for a particular claim ticket. For finding one coat, the ticket is convenient. For a full stock count, you need the inventory. You can compare the methods only after you know why the visitor came.
