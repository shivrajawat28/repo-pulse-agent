# Repo Pulse Agent

An autonomous CLI tool-calling agent built from scratch with **LangChain** and **Groq** (`ChatGroq` running `qwen/qwen3.8-27b`). It inspects and compares open-source Python projects in real time by fetching live GitHub repository metrics and PyPI package release metadata—without relying on stale LLM training data.

---

## What Problem It Solves

Standard LLMs cannot verify current GitHub star counts, open issue backlogs, or the latest PyPI release versions. **Repo Pulse Agent** bridges that gap using explicit tool binding and a lightweight, transparent ReAct-style execution loop:

- **Zero-framework-bloat control loop:** Implements the `while True` tool-calling cycle directly with `langchain-core` message primitives (`SystemMessage`, `HumanMessage`, `ToolMessage`) instead of hiding execution behind opaque high-level agent abstractions.
- **Live multi-source synthesis:** Automatically decides which tools to invoke—often calling GitHub and PyPI across multiple repositories/packages in a single query—and synthesizes side-by-side comparisons.
- **Fast inference:** Powered by Groq's low-latency API via `langchain-groq`.

---

## Architecture Flow

```text
+------------+     +------------------------+     +--------------------------+
| User Query | --> | ChatGroq (bind_tools)  | --> | Manual ReAct while-loop  |
+------------+     +------------------------+     +--------------------------+
                             ^                                 |
                             |                                 | ai_msg.tool_calls
                             |                                 v
+----------------+   +---------------+     +-----------------------------------+
| Final Response |   |  ToolMessage  | <-- | get_github_stats & get_pypi_latest|
+----------------+   +---------------+     +-----------------------------------+
       ^                     |                     (GitHub REST API & PyPI JSON)
       |                     +---- appends to message history & loops back
       |
       +---- returned when ai_msg.tool_calls is empty
```

1. **User Query** enters `ask_agent(query)` wrapped with a `SystemMessage` and `HumanMessage`.
2. **`ChatGroq` (`bind_tools`)** evaluates the prompt against the bound tool schemas (`qwen/qwen3.8-27b`, `temperature=0`).
3. **Manual ReAct `while` loop** checks `ai_msg.tool_calls`. If tool calls are requested, it dispatches each call to `get_github_stats` and/or `get_pypi_latest`.
4. **`ToolMessage`** wraps each live API result with its matching `tool_call_id` and appends it to the conversation history for the next model turn.
5. **Final Response** is returned to the CLI once the model produces an `AIMessage` with no remaining `tool_calls`.

---

## Tools Overview

| Tool Name | Parameters | API Endpoint | Purpose |
| :--- | :--- | :--- | :--- |
| `get_github_stats` | `owner: str`, `repo: str` | `https://api.github.com/repos/{owner}/{repo}` | Fetches live star count, open issues, primary language, and repository description. |
| `get_pypi_latest` | `package_name: str` | `https://pypi.org/pypi/{package_name}/json` | Fetches the latest published version and package summary (up to 150 chars) from PyPI. |

---

## Quickstart Setup

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd langchain_project_practise
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

### 5. Run the CLI agent

```bash
python main.py
```

Type `exit` or `quit` at any prompt to close the session.

---

## Example CLI Interaction

```text
Smart Repo & Package Inspector Ready! ('Enter exit to exit)

Enter your question: Compare langchain and fastapi on GitHub stars, open issues, and latest PyPI version.
Tool calling get_github_stats with args {'owner': 'langchain-ai', 'repo': 'langchain'}
Tool calling get_pypi_latest with args {'package_name': 'langchain'}
Tool calling get_github_stats with args {'owner': 'fastapi', 'repo': 'fastapi'}
Tool calling get_pypi_latest with args {'package_name': 'fastapi'}

Answer:
Here is a live comparison between **LangChain** and **FastAPI** based on current GitHub and PyPI data:

| Metric | LangChain (`langchain-ai/langchain`) | FastAPI (`fastapi/fastapi`) |
| :--- | :--- | :--- |
| **GitHub Stars** | ~106k+ | ~84k+ |
| **Open Issues** | Live count from GitHub API | Live count from GitHub API |
| **Primary Language** | Python | Python |
| **Latest PyPI Version** | Live version from PyPI | Live version from PyPI |
| **Summary** | Building applications with LLMs through composability | FastAPI framework, high performance, easy to learn, fast to code, ready for production |
```
# repo-pulse-agent
