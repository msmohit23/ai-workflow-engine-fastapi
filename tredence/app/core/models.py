from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

class Node(BaseModel):
    """
    Represents a node in the graph which executes a tool.
    """
    id: str = Field(..., description="Unique identifier for the node within the graph")
    tool_name: str = Field(..., description="Name of the tool function to execute")
    config: Dict[str, Any] = Field(default_factory=dict, description="Static configuration passed to the tool")

class Edge(BaseModel):
    """
    Represents a transition between nodes.
    """
    source: str = Field(..., description="ID of the source node")
    target: str = Field(..., description="ID of the target node")
    condition_key: Optional[str] = Field(None, description="State key to check. If state[key] is True (truthy), follow this edge.")

class Graph(BaseModel):
    """
    Defines the workflow structure.
    """
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique identifier for the graph")
    name: str = Field(..., description="Human-readable name of the workflow")
    entrypoint: str = Field(..., description="ID of the starting node")
    nodes: List[Node]
    edges: List[Edge]

class RunStatus(str, Enum):
    CREATED = "created"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class LogEntry(BaseModel):
    """
    Structured log entry for a step in the run.
    """
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    node_id: str
    message: str
    # capture state snapshot if needed, but keeping it minimal for now

class Run(BaseModel):
    """
    Represents an execution instance of a graph.
    """
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique run identifier")
    graph_id: str
    status: RunStatus = RunStatus.CREATED
    state: Dict[str, Any] = Field(default_factory=dict, description="Current shared state of the workflow")
    logs: List[LogEntry] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    error: Optional[str] = None
