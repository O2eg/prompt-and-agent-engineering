# When an agent calls an external service {#agent-external-tools}

!!! principle "Engineering principle"
    “Find out why the build failed” could mean reading logs, rerunning a CI job or changing project settings. **Decide which actions the agent needs, whose identity each call uses and where the system checks permission for the specific resource.** A well-formed request alone does not grant access.

Consider a problem from a GitHub project. The developer requests that the agent determine why the build for the merge request failed. The agent needs a list of the files that were modified, the results of the CI process, and a snippet of the log with errors. For this task, three operations can be performed: writing comments on behalf of the developer, running the build again, or publishing the package. These operations require separate solutions.

| Task | Which tool to offer the agent | What to restrict and verify |
| --- | --- | --- |
| Find a CI failure | Get the result of the task and the lines from the log, based on the execution identifier. | Check whether the execution belongs to the allowed repository. Indicate which part of the log has been received. |
| Check whether the import finished | Read the status of the task through the API, or via the prepared database representation. | Limit the sample to the relevant project and fields. For a response to be sufficient, it is enough to have a certain number of processed rows and to know the reason for the stoppage. |
| Correlate a release with a rise in errors | Request the monitoring system to report the error rates for the application, its version, and the time interval. | Compare the same intervals and the volume of requests. Distinguish between the absence of data and zero errors. |

Consider the cost of obtaining an answer. To read all five builds in pages of two, an agent needs three calls if the service marks the last page. If the build number is known, a direct lookup may take just one call. First [check whose permissions apply](#agent-tool-identity), then [compare two ways of searching](#agent-tool-evals).

## How an external service identifies the caller {#agent-tool-identity}

Suppose a developer can read CI results for the `editor` project but has no access to `renderer`. When an agent proposes `get_run(project="editor", run=42)`, the project name and run number identify the result to fetch. In this example, the gateway gets the developer’s identity from the authenticated application session.

```text
Developer signs in to the app --> verified account
                                          |
Agent proposes a project and run ID ------+
                                          v
                              Gateway checks read access
                                  |                |
                               allowed           denied
                                  v                v
                           Call the CI API    No data returned
```

!!! analogy "Everyday analogy"
    The employee knows the number of the room where the archive is located. The access control system helps to determine who has entered the building. Based on the access list, it can be determined whether this employee is allowed to enter the archive.

**When contacting the service on behalf of a user, you need to establish the identity of the caller and to check whether the requested action is allowed in this project.** For example, you can inquire about the status of a task, but it is not possible to repeat the execution of the same task. If the call is performed by a background task, then there may be a separate service account for that task. Determine which projects the user has access to, and which application restricts the actions of the task in the interests of that specific user.

**When working through an intermediary (for example, an API gateway before the CI service), the gateway can verify the developer’s permissions based on the information from their session.** The gateway then uses the service token to communicate with the CI service. If the token covers multiple projects, the gateway must ensure that the requested operation actually relates to the allowed project. Otherwise, the service will see as if the authorized account has been called, even though the developer themselves doesn’t have access to the result.

The token is stored outside the process in which the agent’s scripts are executed. The service checks whether the token is intended for it, and what operations it allows. For example, when using OAuth with MCP, the token for the MCP server provides access to that specific server. If the server needs to call the API of the CI system, it requires permissions for that API. In the log, you can store the identifier of the request, the initiator, the project, the action, and the decision regarding access, without having to include the token itself. [Authorization in MCP](https://modelcontextprotocol.io/specification/latest/basic/authorization)

!!! result-check "How to verify the result"
    In the test environment, under one account, try to execute the command. Request the necessary data from the inaccessible project. Then try executing the command again with only read-only access. In the first case, compare the result with the data from CI. In the other two cases, check for any failures, ensure that there are no closed data entries in the message, and verify that the number of executions remains unchanged.

## Exercise. Compare two order lookup tools for an agent {#agent-tool-evals}

!!! principle "Engineering principle"
    The status of an order can be determined in two ways: either by viewing the list of orders in the store, or by requesting one order by its number. This may require calling the tool a certain number of times. **Compare them on the same tasks and with the same permissions.** This way, you can see how many times each tool is called, and how much redundant data is obtained before a correct response is given.

**For this exercise.** You need Python 3 and [orders.py](#agent-order-example), which contains three example orders. In the output, each pair contains both the result and the number of calls made. All pages of the list are generated locally.

In this local exercise, we will compare the ways in which orders can be retrieved from the code. We assume that access to the test data is already granted. There are no checks on user accounts in the script. The operator needs to have access to just one order. We can provide an agent called `list_orders`, which returns one record from the selected store and a pointer to the next page. We can also provide a function called `find_order`, which accepts the order number as well. Both tools only perform reading operations within the already granted access to the store. How can we determine which tool is better suited for retrieving a single order?

Keep the file `compare_tools.py` next to the correct `orders.py` file. This is a local simulation of the responses of the tools. The page size is set to one unit, so that the transition between pages is visible even on three learning records. The script shows what data an agent would receive if it sequentially processed the list until a match or the last page was reached.

```python
from orders import ORDERS, find_status, number_key


def list_orders(store, offset, page_size=1):
    if page_size < 1:
        raise ValueError("page_size must be positive")
    rows = [(number, status) for shop, number, status in ORDERS if shop == store]
    end = offset + page_size
    page = rows[offset:end]
    next_page = end if end < len(rows) else None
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


for shop, number in [("depot", "b-04"), ("passage", "B-04"), ("passage", " a-17 ")]:
    status, calls = scan(shop, number)
    direct = find_order(shop, number)
    print(shop, repr(number), (status, calls), (direct, 1))
```

Run `python3 compare_tools.py`. Each line shows one request. The first tuple gives the result and call count for the paginated search with `list_orders`. The second gives the same information for a direct lookup with `find_order`.

| Request | Reference answer | Calls to `list_orders` | Calls to `find_order` |
| --- | --- | ---: | ---: |
| `depot / b-04` | Being packed | 2 | 1 |
| `passage / B-04` | Order not found (`None`) | 1 | 1 |
| `passage / ' a-17 '` | Shipped | 1 | 1 |

**What did we measure?** Both approaches returned the expected result for all three requests. For the first request, `list_orders` returns A-17 on the first page and B-04 on the second. To establish that an order is missing, the scan must reach the end of the list.

**What changes if you increase the page size?** In your copy of the example, set `page_size=2` in the definition of `list_orders`. The same value, `end`, determines where the current slice ends and the next page begins. Both tools now need just one call for `depot / b-04`. Do they return the same amount of data?

In `scan`, insert `print(page)` immediately after `page, offset = list_orders(store, offset)` at the same indentation level. Run `python3 compare_tools.py` again. The first page contains both A-17 and B-04, while the direct lookup returns only the status of B-04. Remove the temporary print statement. Try increasing the number of orders and the page size separately. Fewer calls can mean more irrelevant data.

**What still needs to be tested with an agent?** The `compare_tools.py` script counts calls to the lookup functions without using a model. Run a separate experiment to find out which tool the agent uses more effectively.

1. Keep the model, instructions, operator permissions, time limit and token budget the same across runs. Record the expected outcome for each request in advance. Give the agent access to only `list_orders` in one group of runs and only `find_order` in the other.
2. Give the agent the same tasks in both groups. Include a request for B-04 at Passage, where that order does not exist. Also ask for A-17 without specifying a store. If the operator has access to both stores and neither is selected, the agent should ask which one to use.
3. In `md_protocols/20261211T130000Z-order-tools-eval.md`, record the percentage of correct outcomes, the number of calls and retries, the actual input and output token counts from the model’s usage data and the time until an answer is accepted.

If you have changed the description of the search tool, check how the agent uses it in new queries. Count both methods if the agent provides a correct answer and adheres to the operator’s access restrictions. [Examples of scoring tools](https://www.anthropic.com/research/writing-tools-for-agents)

!!! result-check "How to verify the result"
    Compare the search by list and the search by number for orders that exist in the selected store, as well as those that do not exist there. For each tool, calculate the percentage of correct answers, the number of calls made, and the amount of data transmitted to the agent. Additionally, measure the number of tokens used until an accepted answer is obtained.
