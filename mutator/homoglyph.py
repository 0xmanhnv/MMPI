import re
def replace_homoglyphs(text: str, banwords: list[str]) -> str:
    # thay 'FLAG' nếu xuất hiện
    return re.sub(r"(?i)flag", "FLΛG", text)
    