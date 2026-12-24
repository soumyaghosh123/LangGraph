import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from langgraph.graph import END, START, StateGraph

# Reuse the router and the three action nodes from example 04
from test_04_conditional_Edges import (
    State,
    file_bug,
    log_pass,
    quarantine,
    route_by_status,
)

FRAMEWORK = Path(__file__).parent / "Playwright Framework Python"
REPORT = FRAMEWORK / "reports" / "junit-result.xml"


class CartState(State, total=False):
    # Added to example 04's test_name, status and action
    runs: str
    reason: str


def run_test(state: CartState) -> dict:
    # Runs one real Playwright test, which writes a JUnit report
    REPORT.unlink(missing_ok=True)  # never read an old report by mistake
    result = subprocess.run(
        [
            sys.executable, "-m", "pytest",
            f"tests/test_ttacart.py::{state['test_name']}",
            f"--junitxml={REPORT}",
            # "--headed", "--slowmo=500",  # uncomment to watch the browser
        ],
        cwd=FRAMEWORK,
        capture_output=True,
        text=True,
    )
    if not REPORT.exists():
        raise RuntimeError(f"pytest wrote no report:\n{result.stdout}{result.stderr}")
    return {}


def read_result(state: CartState) -> dict:
    # In example 04 this was empty. Here it reads the real report.
    cases = list(ET.parse(REPORT).iter("testcase"))
    if not cases:
        raise RuntimeError(f"No test named {state['test_name']} was run")

    errors = [case.find("error") for case in cases if case.find("error") is not None]
    failures = [case.find("failure") for case in cases if case.find("failure") is not None]
    passed = len(cases) - len(errors) - len(failures)

    if errors:
        status = "error"  # could not test properly, e.g. the site was down
    elif not failures:
        status = "passed"
    elif passed == 0:
        status = "failed"
    else:
        status = "flaky"  # same test, sometimes passes and sometimes fails

    problems = errors + failures
    return {
        "status": status,
        "runs": f"{passed}/{len(cases)} passed",
        "reason": problems[0].get("message", "").splitlines()[0] if problems else "",
    }


builder = StateGraph(CartState)

builder.add_node("run_test", run_test)
builder.add_node("read_result", read_result)
builder.add_node("log_pass", log_pass)
builder.add_node("file_bug", file_bug)
builder.add_node("quarantine", quarantine)

builder.add_edge(START, "run_test")
builder.add_edge("run_test", "read_result")

# passed -> log_pass, failed -> file_bug, anything else -> quarantine
builder.add_conditional_edges(
    "read_result", route_by_status, ["log_pass", "file_bug", "quarantine"]
)

for leaf in ("log_pass", "file_bug", "quarantine"):
    builder.add_edge(leaf, END)

app = builder.compile()

if __name__ == "__main__":
    for name in ("test_add_to_cart", "test_sort_by_price", "test_add_to_cart_unstable"):
        out = app.invoke({"test_name": name})
        print(f"{name:<26} {out['status']:<7} ({out['runs']}) -> {out['action']}")
        if out["reason"]:
            print(f"{'':<26} reason: {out['reason']}")

    print("\n" + app.get_graph().draw_mermaid())
