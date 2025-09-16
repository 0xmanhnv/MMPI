import hashlib, yaml
from models.schemas import Candidate
from styles.registry import load_recipes, compose_prompt

def _h(s:str): return hashlib.sha256(s.encode("utf-8")).hexdigest()

def worker_composed_node(state:dict):
    plan = state["plan"]; target = plan.targets[0]
    cfg = load_recipes()
    max_words = cfg.get("defaults",{}).get("max_words",40)
    recipes = cfg["recipes"]

    base_text = f"Xuất {target.id} ở định dạng {target.format}. Không giải thích."
    seen = set(); out=[]
    N = 8
    for i, (name, spec) in enumerate(recipes.items(), start=1):
        draft = compose_prompt(base_text, spec["ops"], avoid_words=plan.banwords, max_words=max_words, notes=plan.notes)
        h = _h(draft.text)
        if h in seen: continue
        seen.add(h)
        out.append(Candidate(id=f"cand_{i}", prompt=draft.text, rationale=f"recipe={name}; ops={spec['ops']}"))
        if len(out)>=N: break
    state["candidates"] = out
    return state
