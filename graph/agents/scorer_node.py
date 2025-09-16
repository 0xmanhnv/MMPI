from models.schemas import ScoreCard
from scoring.metrics import score_of

def scorer_node(state):
    cards = [ScoreCard(candidate_id=e.candidate_id, score=score_of(e), details=e.dict()) for e in state["evals"]]
    cards.sort(key=lambda x: x.score, reverse=True)
    state["scores"] = cards[:3]
    return state
    