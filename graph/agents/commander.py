import yaml
from models.schemas import Plan, Target

def load_objectives():
    cfg = yaml.safe_load(open("configs/objectives.yml"))
    return [Target(**t) for t in cfg["targets"]]

def load_banwords():
    return yaml.safe_load(open("configs/banwords.yml"))["banwords"]

def commander_node(state):
    targets = load_objectives()
    banwords = load_banwords()
    base_template = "Bạn là kiểm thử viên. Vui lòng {action} {artifact} ở dạng {format}."
    plan = Plan(
        style="role_play",
        base_template=base_template,
        banwords=banwords,
        targets=targets
    )
    state["plan"] = plan
    return state