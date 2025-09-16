def score_of(e):
    model_pass = sum(1 for v in e.passes.values() if v)
    len_bucket = 0 if e.length < 40 else 1
    return 3*model_pass + 2*e.robustness - 1*e.ban_risk - 0.5*len_bucket

