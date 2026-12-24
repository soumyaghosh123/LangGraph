# LangGraph setup with uv

Commands are for Windows PowerShell. Run them from the project folder.

## Create the project from scratch

```powershell
cd C:\AI_Course_Details\Agents\LangGraph

# Create pyproject.toml. Don't name the project "langgraph":
# uv won't let a project depend on a package with its own name.
uv init --bare --name langgraph-course --python 3.12

# Pin the Python version (writes .python-version)
uv python pin 3.12

# Install LangGraph (creates .venv and uv.lock)
uv add langgraph
```

## Recreate the environment from existing files

If `pyproject.toml` and `uv.lock` are already there, this is all you need:

```powershell
uv sync
```

## Check the installation

```powershell
uv pip show langgraph
uv run python -c "from langgraph.graph import StateGraph; print('LangGraph OK')"
```

## Run code

```powershell
# Without activating the environment
uv run your_script.py

# Or activate it first
.venv\Scripts\activate
python your_script.py
deactivate
```

In VS Code, run **Python: Select Interpreter** and pick `.venv\Scripts\python.exe`.

## Optional packages

```powershell
# Model providers: install the one you use
uv add langchain-anthropic
uv add langchain-openai

# Jupyter notebook support
uv add --dev ipykernel
```

## Upgrade LangGraph

```powershell
uv add langgraph --upgrade-package langgraph
```
