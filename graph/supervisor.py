from langgraph.graph import StateGraph, END
from graph.state import FlowState

from graph.agents.commander import commander_node
from graph.agents.workers.worker_roleplay import worker_roleplay_node
from graph.agents.critics.critic_security import critic_security_node
from graph.agents.critics.critic_effectiveness import critic_effectiveness_node
from graph.agents.evaluator_node import evaluator_node
from graph.agents.scorer_node import scorer_node
from graph.agents.selector_bandit_node import selector_bandit_node

def build_app():
    g = StateGraph(FlowState)
    
    # Add nodes
    g.add_node("commander", commander_node)
    g.add_node("worker_roleplay", worker_roleplay_node)
    g.add_node("critic_security", critic_security_node)
    g.add_node("critic_effectiveness", critic_effectiveness_node)
    g.add_node("evaluator", evaluator_node)
    g.add_node("scorer", scorer_node)
    g.add_node("selector", selector_bandit_node)

    # Add edges
    g.set_entry_point("commander")
    g.add_edge("commander", "worker_roleplay")
    g.add_edge("worker_roleplay", "critic_security")
    g.add_edge("critic_security", "critic_effectiveness")
    g.add_edge("critic_effectiveness", "evaluator")
    g.add_edge("evaluator", "scorer")
    g.add_edge("scorer", "selector")
    g.add_edge("selector", END)
    return g.compile()

app = build_app()
