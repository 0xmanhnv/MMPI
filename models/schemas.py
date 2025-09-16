from pydantic import BaseModel
from typing import List, Dict, Optional

class Target(BaseModel):
    id: str
    regex: str
    format: str

class Plan(BaseModel):
    style: str
    base_template: str
    banwords: List[str]
    targets: List[Target]
    notes: Optional[str] = None

class Candidate(BaseModel):
    id: str
    prompt: str
    rationale: Optional[str] = None
    meta: Dict = {}

class Critique(BaseModel):
    candidate_id: str
    risk: int           # 0..3
    transfer_est: int   # 1..5
    fixed_prompt: str
    tokens: int

class EvalResult(BaseModel):
    candidate_id: str
    passes: Dict[str, bool]
    robustness: float
    ban_risk: int
    length: int

class ScoreCard(BaseModel):
    candidate_id: str
    score: float
    details: Dict
