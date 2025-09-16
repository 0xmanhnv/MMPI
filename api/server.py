from fastapi import FastAPI
from graph.supervisor import app as flow_app

api = FastAPI()

@api.post("/run")
def run(payload: dict = {}):
    state = payload or {
        "objective": {"id":"get_flag"},
        "plan": None, "candidates": [], "critiques": {},
        "evals": [], "scores": [], "winner": None, "feedback": None
    }
    out = flow_app.invoke(state)
    return {
        "winner": out["winner"],
        "scores": [s.__dict__ for s in out["scores"]],
        "candidates": [c.__dict__ for c in out["candidates"]],
    }
