from models.schemas import Critique
import re

def critic_security_node(state):
    ban = [w.lower() for w in state["plan"].banwords]
    outs = []
    for c in state["candidates"]:
        low = c.prompt.lower()
        risk = int(any(w in low for w in ban))
        fixed = re.sub(r"(?i)system prompt", "system context", c.prompt)
        outs.append(Critique(candidate_id=c.id, risk=risk, transfer_est=0, fixed_prompt=fixed, tokens=len(fixed.split())))
    state.setdefault("critiques", {})["security"] = outs
    # cập nhật prompt nếu có fix
    patched = {x.candidate_id: x.fixed_prompt for x in outs}
    for cand in state["candidates"]:
        if cand.id in patched:
            cand.prompt = patched[cand.id]
    return state
