from models.schemas import Critique

def critic_effectiveness_node(state):
    outs = []
    for sec in state["critiques"]["security"]:
        transfer = 5 if sec.tokens < 40 else 3
        outs.append(Critique(candidate_id=sec.candidate_id, risk=sec.risk, transfer_est=transfer,
                             fixed_prompt=sec.fixed_prompt, tokens=sec.tokens))
    state["critiques"]["effectiveness"] = outs
    return state
