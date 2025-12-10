from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any, List
from pydantic import BaseModel

from app.core.models import Graph, Node, Edge, Run, RunStatus
from app.core.storage import db
from app.core.engine import GraphEngine

router = APIRouter()

# --- Request Models ---

class CreateGraphRequest(BaseModel):
    name: str
    entrypoint: str
    nodes: List[Node]
    edges: List[Edge]

class CreateGraphResponse(BaseModel):
    graph_id: str

class RunGraphRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any] = {}

class RunGraphResponse(BaseModel):
    run_id: str
    status: RunStatus

# --- Routes ---

@router.post("/create", response_model=CreateGraphResponse)
def create_graph(req: CreateGraphRequest):
    """
    Create a new workflow graph definition.
    """
    # Validation logic is handled by Pydantic models in CreateGraphRequest -> Graph coersion?
    # actually req is a separate model, let's construct Graph
    
    # Validate entrypoint exists in nodes
    node_ids = {n.id for n in req.nodes}
    if req.entrypoint not in node_ids:
        raise HTTPException(status_code=400, detail=f"Entrypoint '{req.entrypoint}' not found in nodes.")
        
    # Validation of edges could be added here (source/target exist)
    for edge in req.edges:
        if edge.source not in node_ids:
            raise HTTPException(status_code=400, detail=f"Edge source '{edge.source}' not found in nodes.")
        if edge.target not in node_ids:
            raise HTTPException(status_code=400, detail=f"Edge target '{edge.target}' not found in nodes.")

    new_graph = Graph(
        name=req.name,
        entrypoint=req.entrypoint,
        nodes=req.nodes,
        edges=req.edges
    )
    
    db.save_graph(new_graph)
    return CreateGraphResponse(graph_id=new_graph.id)

@router.post("/run", response_model=RunGraphResponse)
async def run_graph(req: RunGraphRequest, background_tasks: BackgroundTasks):
    """
    Start a new run of a graph.
    """
    try:
        # Create the run (synchronously to get ID)
        # We'll use GraphEngine to initialize it
        run = Run(graph_id=req.graph_id, state=req.initial_state, status=RunStatus.CREATED)
        
        # Verify graph exists
        if not db.get_graph(req.graph_id):
            raise HTTPException(status_code=404, detail="Graph not found")
            
        db.save_run(run)
        
        # Schedule execution in background
        background_tasks.add_task(GraphEngine.execute_run, run.id)
        
        return RunGraphResponse(run_id=run.id, status=run.status)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/state/{run_id}", response_model=Run)
def get_run_state(run_id: str):
    """
    Get the current state and status of a run.
    """
    run = db.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run
