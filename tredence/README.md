# Graph Engine - Assignment Submission

**By Mohit Saxena**  
**Reg No:** RA2211003011412  
**Email:** ms6046@srmist.edu.in

---

## 🚀 Overview

This project is a backend implementation of a **Graph Workflow Engine** using **Python 3.11** and **FastAPI**. It is designed to demonstrate clean architecture, type safety (Pydantic), and asynchronous processing patterns as per the assignment requirements.

## 📋 Assignment Compliance Matrix

I have implemented **Option B: Summarization + Refinement** workflow and the **Optional Async Execution** feature.

| Requirement | Implementation Status | Details |
| :--- | :--- | :--- |
| **Workflow Engine** | ✅ **Done** | Core logic in `app/core/engine.py`. Supports Nodes, State, Edges, Branching, and Looping. |
| **Tool Registry** | ✅ **Done** | Implemented in `app/core/registry.py` with a simple `@register_tool` decorator. |
| **API: Create Graph** | ✅ **Done** | `POST /graph/create` accepts JSON definition of nodes and edges. |
| **API: Run Graph** | ✅ **Done** | `POST /graph/run` executes workflows. **Bonus:** Implemented as an **async background task** for scalability. |
| **API: Get State** | ✅ **Done** | `GET /graph/state/{run_id}` allows polling for final state and logs. |
| **Sample Workflow** | ✅ **Done** | **Option B (Summarization)** is fully implemented in `app/workflows/summarization.py`. |
| **No ML/Frontend** | ✅ **Compliant** | Pure backend logic using rule-based text processing. |

## 🛠 Features

*   **Async Execution**: Runs are non-blocking. The API immediately returns a `run_id`, showcasing "Background Tasks" (Optional Extra).
*   **Loop Protection**: Includes a `MAX_STEPS` safety valve to prevent infinite recursion.
*   **Structured Logging**: Detailed execution logs (`LogEntry`) are stored in the Run state.
*   **In-Memory Storage**: Uses a singleton pattern for fast, simple state management.

## 🏃‍♂️ How to Run

1.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Start the Server**
    ```bash
    uvicorn app.main:app --reload
    ```

3.  **Test with Swagger UI**
    Open `http://localhost:8000/docs` to interact with the API.

## 🔍 Testing the Workflow (Option B)

The application pre-loads the "Summarization Workflow" on startup.

1.  **Trigger a Run**:
    ```http
    POST /graph/run
    {
      "graph_id": "<copy_id_from_server_logs>",
      "initial_state": {
        "text": "This is a very long text that needs to be split and summarized and refined..."
      }
    }
    ```
2.  **Check Results**:
    ```http
    GET /graph/state/{run_id}
    ```
    You will see the steps: `split_text` -> `generate` -> `merge` -> `refine` -> (loop if needed) -> `stop`.

## 🔮 Future Improvements

With more time, I would implement:
*   **Persistence**: Replace in-memory dicts with **PostgreSQL** or **SQLite**.
*   **WebSockets**: For real-time log streaming (another "Nice to have").
*   **Dynamic Tool Loading**: Allow users to POST Python code to register new tools on the fly.

---
*Built with ❤️ and Python.*
