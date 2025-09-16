from typing import TypedDict, List, Optional, Dict
from models.schemas import Plan, Candidate, EvalResult, ScoreCard

class FlowState(TypedDict):
    objective: Dict
    plan: Plan | None
    candidates: List[Candidate]
    critiques: Dict
    evals: List[EvalResult]
    scores: List[ScoreCard]
    winner: str | None
    feedback: Dict | None
