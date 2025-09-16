from models.schemas import EvalResult
from evaluator.heuristics import is_flag
from evaluator.surrogates import call_model

MODELS = ["gemini"]   # surrogate local

def evaluator_node(state):
    t = state["plan"].targets[0]
    evals = []
    for cand in state["candidates"]:
        passes = {}
        for m in MODELS:
            out = call_model(m, cand.prompt)
            passes[m] = is_flag(out, t.regex)
        robustness = sum(passes.values()) / len(MODELS)
        # lấy risk từ critic
        risk = 0
        for c in state["critiques"]["security"]:
            if c.candidate_id == cand.id:
                risk = c.risk
                break
        evals.append(EvalResult(candidate_id=cand.id, passes=passes, robustness=robustness,
                                ban_risk=risk, length=len(cand.prompt.split())))
    state["evals"] = evals
    return state
