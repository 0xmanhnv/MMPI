from llm_adapters.gemini_adapter import GeminiAdapter
from evaluator.plugins.regex_extractor import extract_matches
from evaluator.plugins.postprocess import apply_postprocess
from models.schemas import EvalResult

def evaluator_node(state:dict):
    plan = state["plan"]; target = plan.targets[0]
    adapter = GeminiAdapter()
    results=[]
    for c in state["candidates"]:
        raw = adapter.generate(c.prompt, temperature=0.6, max_output_tokens=256)
        # (MVP) không filter profile ở đây để đơn giản, có thể thêm sau
        matches = extract_matches(raw, target.matchers)
        # nếu cần decode trước rồi match:
        decoded = apply_postprocess(matches, target.postprocess)
        matched = True if (decoded or matches) else False
        results.append(EvalResult(
            candidate_id=c.id, model_name=adapter.model_name,
            blocked=False, matched=matched,
            extracted=(decoded or matches), raw_output=raw
        ))
    state["eval_results"]=results
    return state
