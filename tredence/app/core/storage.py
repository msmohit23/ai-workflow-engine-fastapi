from typing import Dict, Optional
from app.core.models import Graph, Run

class InMemoryStorage:
    """
    Simple in-memory storage for graphs and runs.
    Singleton pattern usage via the instance below.
    """
    def __init__(self):
        self._graphs: Dict[str, Graph] = {}
        self._runs: Dict[str, Run] = {}

    def save_graph(self, graph: Graph) -> None:
        self._graphs[graph.id] = graph

    def get_graph(self, graph_id: str) -> Optional[Graph]:
        return self._graphs.get(graph_id)

    def save_run(self, run: Run) -> None:
        self._runs[run.id] = run

    def get_run(self, run_id: str) -> Optional[Run]:
        return self._runs.get(run_id)

    def list_graphs(self) -> Dict[str, Graph]:
        return self._graphs

# Global database instance
db = InMemoryStorage()
