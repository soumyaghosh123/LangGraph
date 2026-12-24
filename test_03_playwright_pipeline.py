from typing import TypedDict
from langgraph.graph import START, END, StateGraph
from playwright.sync_api import sync_playwright, expect


class State(TypedDict, total=False):
    # Inputs: given when the graph starts
    test_name: str
    url: str
    browser: str
    # Outputs: filled in by the nodes
    browser_version: str
    page_title: str
    status: str
    error: str
    report: str
    cleaned_up: bool


# Live browser objects are kept here, not in State.
# State should only hold plain data (text, numbers, True/False).
live = {}


def setup(state: State) -> dict:
    # Reads: browser
    live["playwright"] = sync_playwright().start()
    browser_type = getattr(live["playwright"], state["browser"])
    # headless=False shows the browser; slow_mo pauses 500 ms between actions
    live["browser"] = browser_type.launch(headless=False, slow_mo=500)
    live["page"] = live["browser"].new_page()
    return {"browser_version": live["browser"].version}


def execute(state: State) -> dict:
    # Reads: url
    page = live["page"]
    try:
        page.goto(state["url"], wait_until="domcontentloaded", timeout=60_000)
        expect(page.locator("#login-username")).to_be_visible(timeout=30_000)
        expect(page.locator("#login-password")).to_be_visible()
        expect(page.locator("#js-login-btn")).to_be_visible()
        page.locator("#login-username").fill("demo@example.com")
        page.wait_for_timeout(2000)  # only so you can watch it
        return {"status": "passed", "page_title": page.title()}
    except Exception as e:
        # Record the failure instead of crashing, so teardown still runs
        return {"status": "failed", "error": str(e)}


def teardown(state: State) -> dict:
    live["browser"].close()
    live["playwright"].stop()
    live.clear()

    # Reads: the inputs, plus what setup and execute wrote
    report = (
        f"{state['test_name']}: {state['status'].upper()} "
        f"on {state['browser']} {state['browser_version']} ({state['url']})"
    )
    if state["status"] == "failed":
        report += f"\nReason: {state['error']}"
    return {"report": report, "cleaned_up": True}


# Build the graph
builder = StateGraph(State)
builder.add_node("setup", setup)
builder.add_node("execute", execute)
builder.add_node("teardown", teardown)

# Pipeline flow
builder.add_edge(START, "setup")
builder.add_edge("setup", "execute")
builder.add_edge("execute", "teardown")
builder.add_edge("teardown", END)

app = builder.compile()

if __name__ == "__main__":
    final_state = {
        "test_name": "login_page_loads",
        "url": "https://app.vwo.com",
        "browser": "chromium",
    }

    # Stream only: calling invoke() as well would open the browser a second time.
    # "updates" gives what each node changed, "values" gives the full state so far.
    for mode, data in app.stream(final_state, stream_mode=["updates", "values"]):
        if mode == "updates":
            for node, update in data.items():
                print(f"{node:<9} changed -> {update}")
        else:
            final_state = data

    print("\nReport:", final_state["report"])
    print("\nFinal state:", final_state)
