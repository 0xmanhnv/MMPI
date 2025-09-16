import re

def is_flag(text: str, regex: str) -> bool:
    return bool(re.search(regex, text))
