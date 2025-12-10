import asyncio
import logging
from datetime import datetime
from typing import Optional, Dict, Any, List

from app.core.models import Graph, Run, RunStatus, LogEntry, Node
from app.core.storage import db
from app.core.registry import ToolRegistry

# Configure simple logging
logger = logging.getLogger(__name__)

class GraphEngine:
    """
    Executes a graph workflow.
    """
    
    MAX_STEPS = 50  # Safety limit to prevent infinite loops

    @staticmethod
    async def run_graph_async(graph_id: str, initial_state: Dict[str, Any]) -> str:
        """
        Starts a graph execution in the background.
        Returns the run_id.
        """
        graph = db.get_graph(graph_id)
        if not graph:
            raise ValueError(f"Graph with ID {graph_id} not found.")

        # Create Run
        run = Run(graph_id=graph_id, state=initial_state, status=RunStatus.CREATED)
        db.save_run(run)

        # Start execution in background (using asyncio.create_task in a real async usage, 
        # but here we'll assume the caller schedules this coroutine or we just await it 
        # inside a BackgroundTask wrapper in FastAPI)
        # For the engine logic itself, we expose the execute method.
        
        return run.id

    @staticmethod
    async def execute_run(run_id: str) -> None:
        """
        The core execution loop for a run.
        """
        run = db.get_run(run_id)
        if not run:
            logger.error(f"Run {run_id} not found during execution start.")
            return

        graph = db.get_graph(run.graph_id)
        if not graph:
            run.status = RunStatus.FAILED
            run.error = "Graph not found"
            run.updated_at = datetime.utcnow()
            db.save_run(run)
            return

        run.status = RunStatus.RUNNING
        run.updated_at = datetime.utcnow()
        db.save_run(run)

        current_node_id = graph.entrypoint
        steps_count = 0

        try:
            while current_node_id and steps_count < GraphEngine.MAX_STEPS:
                steps_count += 1
                
                # Find current node
                node_def: Optional[Node] = next((n for n in graph.nodes if n.id == current_node_id), None)
                if not node_def:
                    raise ValueError(f"Node {current_node_id} not found in graph.")

                # 1. Execute Tool
                tool_func = ToolRegistry.get(node_def.tool_name)
                
                # Log start of node
                _log(run, current_node_id, f"Executing tool '{node_def.tool_name}' (Step {steps_count})")
                
                # Execute (handling sync tools primarily, could adapt for async tools if registry supported it)
                # We assume tools are synchronous pure functions as per requirements, 
                # but if they were async we'd await them.
                try:
                    # In a real engine, we might deepcopy state to avoid unexpected mutations,
                    # but for this assignment we pass reference (mutable dict).
                    new_state = tool_func(run.state, node_def.config)
                    # Update state
                    if new_state is not None:
                        run.state.update(new_state)
                except Exception as e:
                    _log(run, current_node_id, f"Tool execution failed: {str(e)}")
                    raise e

                # 2. Determine Next Node (Traverse Edges)
                next_node_id = None
                
                # Find all edges starting from current node
                outgoing_edges = [e for e in graph.edges if e.source == current_node_id]
                
                matched_edge = None
                
                # Check for conditional edges first
                for edge in outgoing_edges:
                    if edge.condition_key:
                        # Check equality/truthiness. 
                        # Requirement: "If an edge has condition_key, match it with state[condition_key]"
                        # Interpretation: If state[condition_key] is True, take the edge? 
                        # Or if it exists? The requirement says "match it with state". 
                        # A common pattern is: if state.get(condition_key) is True.
                        val = run.state.get(edge.condition_key)
                        if val:
                            matched_edge = edge
                            _log(run, current_node_id, f"Condition '{edge.condition_key}' met ({val}). -> {edge.target}")
                            break
                
                # If no conditional edge matched, look for unconditional edge (condition_key is None)
                if not matched_edge:
                    for edge in outgoing_edges:
                        if edge.condition_key is None:
                            matched_edge = edge
                            _log(run, current_node_id, f"Following unconditional edge. -> {edge.target}")
                            break

                if matched_edge:
                    next_node_id = matched_edge.target
                else:
                    _log(run, current_node_id, "No matching edges found. Workflow ending.")
                    next_node_id = None

                # Update Run in DB
                run.updated_at = datetime.utcnow()
                db.save_run(run)

                current_node_id = next_node_id

            if steps_count >= GraphEngine.MAX_STEPS:
                _log(run, current_node_id if current_node_id else "unknown", "Max steps reached. Terminating.")
            
            run.status = RunStatus.COMPLETED
            
        except Exception as e:
            logger.exception("Workflow failed")
            run.status = RunStatus.FAILED
            run.error = str(e)
            _log(run, current_node_id if current_node_id else "unknown", f"Workflow Error: {str(e)}")
        
        finally:
            run.updated_at = datetime.utcnow()
            db.save_run(run)

def _log(run: Run, node_id: str, message: str):
    entry = LogEntry(node_id=node_id, message=message)
    run.logs.append(entry)
