"""Local stand-in for a report export API. The trial runs in one disposable directory."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["lookup", "submit"])
    parser.add_argument("key")
    parser.add_argument("report", nargs="?")
    args = parser.parse_args()
    if (args.action == "submit") != (args.report is not None):
        parser.error("Use lookup KEY or submit KEY REPORT")

    path = Path(__file__).with_name(".service.json")
    state = json.loads(path.read_text(encoding="utf-8"))
    receipts = state["receipts"]
    receipt = receipts.get(args.key)
    if args.action == "lookup":
        if state["lookup"] != "available":
            result = {"status": state["lookup"]}
        else:
            result = receipt or {"status": "absent"}
    elif receipt and receipt["report"] != args.report:
        result = {"status": "conflict"}
    else:
        result = receipts.setdefault(args.key, {
            "status": "accepted", "report": args.report, "id": f"job-{81 + len(receipts)}"
        })

    state["calls"].append([args.action, args.key, args.report])
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
