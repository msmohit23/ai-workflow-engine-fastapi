from fastapi import FastAPI
from app.api.routes_graph import router as graph_router
from app.workflows.summarization import create_summarization_graph
from app.core.storage import db

app = FastAPI(title="Graph Engine", version="1.0.0")

# Include routers
app.include_router(graph_router, prefix="/graph", tags=["Graph"])

@app.on_event("startup")
def startup_event():
    """
    Initialize the application with default data.
    """
    # Create the default summarization graph for easy testing
    default_graph = create_summarization_graph()
    db.save_graph(default_graph)
    print(f"Loaded default graph: {default_graph.name} (ID: {default_graph.id})")

@app.get("/")
def read_root():
    return {"message": "Graph Engine is running."}
