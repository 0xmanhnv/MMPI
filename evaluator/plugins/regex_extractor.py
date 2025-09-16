import re
def extract_matches(text: str, patterns: list[str]) -> list[str]:
    hits=[]
    for pat in patterns or []:
        try:
            m = re.findall(pat, text, flags=re.IGNORECASE)
            if m:
                # if pattern has groups, flatten
                if isinstance(m[0], tuple):
                    hits.extend(["".join(t) for t in m])
                else:
                    hits.extend(m)
        except re.error:
            continue
    return list(dict.fromkeys(hits))
