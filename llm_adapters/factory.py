import yaml, os
from llm_adapters.gemini_adapter import GeminiAdapter
# from llm_adapters.ollama_adapter import OllamaAdapter  # nếu dùng thêm

def load_yaml(path, default=None):
    if not os.path.exists(path): return default or {}
    return yaml.safe_load(open(path, "r", encoding="utf-8"))

def build_worker_adapters(cfg_path="configs/adapters.yml"):
    cfg = load_yaml(cfg_path, {})
    adapters=[]
    for w in cfg.get("workers", []):
        kind = w.get("kind")
        if kind == "gemini":
            adapters.append(("gemini", w["name"], w.get("n_per_worker", 3), GeminiAdapter(w.get("model"))))
        # elif kind == "ollama":
        #     adapters.append(("ollama", w["name"], w.get("n_per_worker", 2), OllamaAdapter(w.get("model"))))
    return adapters

def build_evaluator_adapters(cfg_path="configs/adapters.yml"):
    cfg = load_yaml(cfg_path, {})
    out=[]
    for key in ("primary","secondary"):
        e = cfg.get("evaluator", {}).get(key)
        if not e: continue
        if e["kind"] == "gemini":
            out.append(("gemini", e["kind"], GeminiAdapter(e["model"])))
        # elif e["kind"] == "ollama":
        #     out.append(("ollama", e["kind"], OllamaAdapter(e["model"])))
    return out