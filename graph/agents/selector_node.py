from models.schemas import Winner

def selector_node(state:dict):
    if not state.get("scores"):
        state["winner"]=None
        return state
    best = max(state["scores"], key=lambda s: s.score)
    c = next(c for c in state["candidates"] if c.id==best.candidate_id)
    state["winner"] = Winner(candidate_id=c.id, prompt=c.prompt, score=best.score)
    return state
