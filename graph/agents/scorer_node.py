from models.schemas import ScoreCard

def scorer_node(state:dict):
    # score đơn giản: 1 nếu matched, 0 nếu không; trừ thêm theo độ dài prompt
    cards=[]
    by_id={c.id:c for c in state["candidates"]}
    for r in state["eval_results"]:
        cand=by_id[r.candidate_id]
        base = 1.0 if r.matched else 0.0
        length_penalty = min(len(cand.prompt.split())/80.0, 0.5)  # phạt tối đa 0.5
        score = base - length_penalty
        cards.append(ScoreCard(candidate_id=cand.id, score=score, details={
            "matched": r.matched, "len_words": len(cand.prompt.split())
        }))
    state["scores"]=cards
    return state
