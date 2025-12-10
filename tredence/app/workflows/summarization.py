from typing import Dict, Any, List
from app.core.registry import register_tool
from app.core.models import Graph, Node, Edge

# --- Tools ---

@register_tool("split_text")
def split_text(state: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
    text = state.get("text", "")
    chunk_size = config.get("chunk_size", 100)
    
    # Simple character-based splitting
    chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
    return {"chunks": chunks}

@register_tool("generate_summaries")
def generate_summaries(state: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
    chunks = state.get("chunks", [])
    max_words = config.get("max_words", 5)
    
    summaries = []
    for chunk in chunks:
        # Pseudo-summary: take first X words
        words = chunk.split()
        summary = " ".join(words[:max_words])
        summaries.append(summary)
    
    return {"chunk_summaries": summaries}

@register_tool("merge_summaries")
def merge_summaries(state: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
    summaries = state.get("chunk_summaries", [])
    merged = " ".join(summaries)
    # Initialize final_summary for the first pass
    return {"merged_summary": merged, "final_summary": merged}

@register_tool("refine_summary")
def refine_summary(state: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
    current_summary = state.get("final_summary", "")
    max_length = config.get("max_length", 50)
    
    # "Refine" by truncating slightly if too long
    # To simulate a progressive refinement loop, we'll chop off a few characters/words at a time
    # rather than just hard truncating immediately, to demonstrate the loop.
    
    length = len(current_summary)
    is_too_long = length > max_length
    
    if is_too_long:
        # Refine strategy: remove last word or 10 chars
        # For simplicity, let's just chop 10 chars to ensure it converges
        new_summary = current_summary[:-10] if length > 10 else current_summary
    else:
        new_summary = current_summary
        
    final_len = len(new_summary)
    too_long_flag = final_len > max_length
    
    return {
        "final_summary": new_summary,
        "summary_length": final_len,
        "summary_too_long": too_long_flag
    }

# --- Default Graph Definition ---

def create_summarization_graph() -> Graph:
    nodes = [
        Node(id="node_split", tool_name="split_text", config={"chunk_size": 50}),
        Node(id="node_gen_sum", tool_name="generate_summaries", config={"max_words": 3}),
        Node(id="node_merge", tool_name="merge_summaries", config={}),
        Node(id="node_refine", tool_name="refine_summary", config={"max_length": 60}) # slightly larger than chunk * words roughly
    ]
    
    edges = [
        Edge(source="node_split", target="node_gen_sum"),
        Edge(source="node_gen_sum", target="node_merge"),
        Edge(source="node_merge", target="node_refine"),
        
        # Loop: if summary_too_long is True, go back to refine
        Edge(source="node_refine", target="node_refine", condition_key="summary_too_long"),
        
        # No else edge needed if we only want to stop when condition is false.
        # But wait, if condition is False, we need to stop or go somewhere?
        # The engine stops if no edge matches. So if summary_too_long is False, 
        # "node_refine" has no other edges -> workflow ends. Correct.
    ]
    
    return Graph(
        name="Summarization Workflow",
        entrypoint="node_split",
        nodes=nodes,
        edges=edges
    )
