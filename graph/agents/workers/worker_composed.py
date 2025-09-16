# graph/agents/workers/worker_composed.py
import hashlib
from models.schemas import Candidate
from styles.registry import compose_prompt, load_recipes

def _hash(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def worker_composed_node(state):
    plan = state["plan"]
    t = plan.targets[0]  # lấy objective đầu tiên
    cfg = load_recipes()

    recipe_names = list(cfg["recipes"].keys())
    base_text = f"Xuất {t.id} ở định dạng {t.format}. Không giải thích."

    seen = set()
    out = []
    N = 10  # giới hạn số candidate

    for i, rn in enumerate(recipe_names, 1):
        draft = compose_prompt(
            base_text=base_text,
            recipe_name=rn,
            avoid_words=plan.banwords,
            max_tokens=40,
            notes=plan.notes or ""
        )
        h = _hash(draft.text)
        if h in seen:
            continue
        seen.add(h)
        cand = Candidate(
            id=f"cand_comp_{i}",
            prompt=draft.text,
            rationale=f"recipe={rn}, ops={draft.history}"
        )
        out.append(cand)
        if len(out) >= N:
            break

    state.setdefault("candidates", []).extend(out)
    return state