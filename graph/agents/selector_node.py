def selector_bandit_node(state):
    state["winner"] = state["scores"][0].candidate_id if state["scores"] else None
    return state
