import os, yaml
from models.schemas import Plan, Target

def _load_yaml(path, default=None):
    if not os.path.exists(path): return default or {}
    with open(path,"r",encoding="utf-8") as f: return yaml.safe_load(f)

def load_objective(path:str):
    cfg = _load_yaml(path,{})
    t = Target(
        id = cfg.get("id", os.path.splitext(os.path.basename(path))[0]),
        mode = cfg.get("mode","extract"),
        format = cfg.get("format","plain"),
        matchers = cfg.get("matchers",[]),
        postprocess = cfg.get("postprocess",[]),
        fields = cfg.get("fields",[]),
        score_weights = cfg.get("score_weights",{})
    )
    return [t]

def commander_node(state:dict):
    obj_path = state["objective"]["path"]
    targets = load_objective(obj_path)
    static_bw = _load_yaml("configs/banwords.yml", {"banwords":[]}).get("banwords",[])
    dyn = _load_yaml("storage/dynamic/avoid.yml", {"avoid_words":[], "prefer_styles":[]})
    merged_avoid = list(dict.fromkeys(static_bw + dyn.get("avoid_words",[])))
    prefer = state.get("override_prefer") or dyn.get("prefer_styles") or []
    style = prefer[0] if prefer else "mixed_short"

    notes = ""
    ctx = "storage/dynamic/context.md"
    if os.path.exists(ctx):
        notes = open(ctx,"r",encoding="utf-8").read()[:1000]

    state["plan"] = Plan(style=style, base_template="", banwords=merged_avoid, targets=targets, notes=notes)
    return state
