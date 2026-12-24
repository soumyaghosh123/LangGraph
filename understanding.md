# Understanding LangGraph

Simple explanations of the code in this folder.

## Running the graph and watching it work

**File:** [test_03_playwright_pipeline.py](test_03_playwright_pipeline.py), the `if __name__ == "__main__":` block

```python
if __name__ == "__main__":
    final_state = {
        "test_name": "login_page_loads",
        "url": "https://app.vwo.com",
        "browser": "chromium",
    }

    for mode, data in app.stream(final_state, stream_mode=["updates", "values"]):
        if mode == "updates":
            for node, update in data.items():
                print(f"{node:<9} changed -> {update}")
        else:
            final_state = data

    print("\nReport:", final_state["report"])
    print("\nFinal state:", final_state)
```

### The idea

Imagine three robot helpers building a LEGO house, one after another. They share one notebook, and each robot writes in it when its job is done. You press **Start**, and a friend tells you everything that happens.

- The **robots** are the nodes: `setup`, `execute` and `teardown`.
- The **notebook** is the state.
- The **friend** is `app.stream(...)`.

### The picture

```text
  YOU write the first page of the notebook:
  test_name, url, browser
           |
           |------------------> PHOTO of your first page
           v
  +------------------+
  |      setup       |----->  NEWS:  "I added browser_version"
  | opens browser    |----->  PHOTO of the whole notebook
  +------------------+
           |
           v
  +------------------+
  |     execute      |----->  NEWS:  "I added status and page_title"
  | checks the page  |----->  PHOTO of the whole notebook
  +------------------+
           |
           v
  +------------------+
  |     teardown     |----->  NEWS:  "I added report and cleaned_up"
  | closes browser   |----->  PHOTO of the whole notebook
  +------------------+
           |
           v
  Keep the LAST photo: it has everything
```

| In the picture | In the code | What you get |
|---|---|---|
| NEWS | `"updates"` | Only the new thing a robot added |
| PHOTO | `"values"` | The whole notebook so far |

### The code, bit by bit

| Code | What it means |
|---|---|
| `if __name__ == "__main__":` | The Start button. The robots only go when you run this file yourself, not when another file imports it. |
| `final_state = {...}` | The first page of the notebook: the test's name, the website and the browser. |
| `for mode, data in app.stream(...)` | "Go, robots! Tell me each time something happens." `mode` says whether it's NEWS or a PHOTO, and `data` is what's inside. |
| `if mode == "updates":` | It's NEWS, so print it on the screen. |
| `for node, update in data.items():` | Split the news into **who** did it (`node`) and **what** they added (`update`). |
| `else: final_state = data` | It's a PHOTO, so keep it and throw away the older one. |
| The two `print` lines | All the robots are done. Read out the report, then the whole notebook. |

### What you see on the screen

```text
setup     changed -> {'browser_version': '161.0.8219.4'}
execute   changed -> {'status': 'passed', 'page_title': 'Login - Wingify'}
teardown  changed -> {'report': 'login_page_loads: PASSED on chromium 161.0.8219.4 (https://app.vwo.com)', 'cleaned_up': True}

Report: login_page_loads: PASSED on chromium 161.0.8219.4 (https://app.vwo.com)
```

The full `Final state` line is printed after this. Your browser version may be different.

### Why use both?

- **NEWS** (`"updates"`) lets you watch the robots work.
- **PHOTO** (`"values"`) gives you the finished notebook at the end.

You could use `app.stream(...)` to watch and then `app.invoke(...)` to get the ending, but that runs everything **twice**, so the browser would open twice too. Asking for both at once means it runs only once.
