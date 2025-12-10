from fastapi.testclient import TestClient
from app.main import app
from app.core.storage import db
import pytest

client = TestClient(app)

@pytest.fixture
def clean_db():
    db._graphs.clear()
    db._runs.clear()

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Graph Engine is running."}

def test_create_and_run_graph():
    # 1. Create Graph
    payload = {
        "name": "API Test Graph",
        "entrypoint": "node1",
        "nodes": [
            {"id": "node1", "tool_name": "split_text", "config": {"chunk_size": 10}}
        ],
        "edges": []
    }
    response = client.post("/graph/create", json=payload)
    assert response.status_code == 200
    graph_id = response.json()["graph_id"]
    
    # 2. Run Graph
    run_payload = {
        "graph_id": graph_id,
        "initial_state": {"text": "Hello World"}
    }
    # Note: The actual background task execution is not awaited by TestClient by default?
    # TestClient runs in same thread usually, but BackgroundTasks might need specific handling or just rely on manual execution in unit tests.
    # However, Starlette TestClient with BackgroundTasks usually runs them after response. 
    # But since our engine is async and TestClient is sync, it might get tricky.
    # For a robust test here, we might verify it returns CREATED status and ID.
    
    response = client.post("/graph/run", json=run_payload)
    assert response.status_code == 200
    run_id = response.json()["run_id"]
    
    # 3. Get Status
    response = client.get(f"/graph/state/{run_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == run_id
    assert data["status"] in ["created", "running", "completed"]
