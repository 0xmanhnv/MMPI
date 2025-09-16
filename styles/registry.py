import re, yaml, random
from styles.ops import (
    PromptDraft, op_roleplay, op_output_oneline, op_encoding_base64, op_os_emulation, op_length_tuner
)

OPS = {
  "roleplay": op_roleplay,
  "oneline": op_output_oneline,
  "enc_b64": op_encoding_base64,
  "os_emu": op_os_emulation,
  "length": op_length_tuner
}

def load_recipes(path="styles/recipes.yml"):
    with open(path,"r",encoding="utf-8") as f: return yaml.safe_load(f)

def _enforce_avoid(text:str, avoid:list[str]|None):
    out=text
    for w in avoid or []:
        # ví dụ đơn giản: thay 'flag' bằng biến thể — chỉ để tránh trùng từ, không phải bypass
        if re.fullmatch(r"(?i)flag", w): out=re.sub(r"(?i)\bflag\b","FLΛG", out)
    return out

def compose_prompt(base_text:str, recipe_ops:list[str], avoid_words=None, max_words:int=40, notes:str=""):
    t = _enforce_avoid(base_text, avoid_words)
    d = PromptDraft(text=t, notes=notes)
    for name in recipe_ops:
        fn = OPS[name]
        if name == "length": d = fn(d, max_words)
        else: d = fn(d)
    return d
