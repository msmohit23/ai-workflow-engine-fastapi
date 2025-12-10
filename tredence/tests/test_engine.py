import pytest
import asyncio
from app.core.models import Graph, Node, Edge, RunStatus
from app.core.engine import GraphEngine
from app.core.registry import register_tool
from app.core.storage import db

# --- Mock Tools ---
@register_tool("tool_add")
def tool_add(state, config):
    val = state.get("value", 0)
    inc = config.get("increment", 1)
    return {"value": val + inc}

@register_tool("tool_check")
def tool_check(state, config):
    val = state.get("value", 0)
    limit = config.get("limit", 5)
    return {"is_high": val >= limit}

@register_tool("tool_check_loop")
def tool_check_loop(state, config):
    val = state.get("value", 0)
    return {"should_loop": val < 3}

# --- Tests ---

@pytest.fixture
def clean_db():
    db._graphs.clear()
    db._runs.clear()

@pytest.mark.asyncio
async def test_linear_execution(clean_db):
    # A -> B
    nodes = [
        Node(id="A", tool_name="tool_add", config={"increment": 10}),
        Node(id="B", tool_name="tool_add", config={"increment": 5})
    ]
    edges = [Edge(source="A", target="B")]
    graph = Graph(name="Linear", entrypoint="A", nodes=nodes, edges=edges)
    db.save_graph(graph)

    # Run
    run_id = await GraphEngine.run_graph_async(graph.id, {"value": 0})
    await GraphEngine.execute_run(run_id)

    run = db.get_run(run_id)
    assert run.status == RunStatus.COMPLETED
    assert run.state["value"] == 15
    # Check logs exist
    assert len(run.logs) > 0

@pytest.mark.asyncio
async def test_loop_execution(clean_db):
    # A (add 1) -> Check -> (should_loop?) End OR A
    nodes = [
        Node(id="A", tool_name="tool_add", config={"increment": 1}),
        Node(id="Check", tool_name="tool_check_loop", config={})
    ]
    edges = [
        Edge(source="A", target="Check"),
        Edge(source="Check", target="A", condition_key="should_loop") 
    ]
    
    graph = Graph(name="Loop", entrypoint="A", nodes=nodes, edges=edges)
    db.save_graph(graph)

    # Start with value 0
    # Steps:
    # 0 -> A(1) -> C(loop=True) -> A(2) -> C(loop=True) -> A(3) -> C(loop=False) -> End
    
    run_id = await GraphEngine.run_graph_async(graph.id, {"value": 0})
    await GraphEngine.execute_run(run_id)

    run = db.get_run(run_id)
    assert run.status == RunStatus.COMPLETED
    assert run.state["value"] == 3
