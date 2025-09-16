import base64

def apply_postprocess(values, steps):
    out = list(values or [])
    for s in steps or []:
        if s == "base64.decode":
            def dec(v):
                try: return base64.b64decode(v).decode("utf-8","ignore")
                except: return v
            out = [dec(v) for v in out]
        elif s == "trim":
            out = [v.strip() for v in out]
        elif s == "lower":
            out = [v.lower() for v in out]
    return out
