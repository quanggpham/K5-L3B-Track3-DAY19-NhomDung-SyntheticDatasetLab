import re
from unicodedata import decimal

from contract_env import Task, Verdict


INTEGER_ANSWER = re.compile(r"-?\d+")
ANSWER_PREFIX = "answer:"


def verify(task: Task, output: str) -> Verdict:
    """Chấm đáp số nguyên trên dòng ANSWER cuối cùng của bài nộp."""
    answer = ""
    for line in reversed(output.splitlines()):
        line = line.strip()
        if line[: len(ANSWER_PREFIX)].lower() == ANSWER_PREFIX:
            answer = line[len(ANSWER_PREFIX) :].strip()
            break

    if not answer:
        return {"pass": False, "reason": "no answer found"}
    if not INTEGER_ANSWER.fullmatch(answer):
        return {"pass": False, "reason": "bad format: expected an integer"}

    expected = str(task["answer"])
    try:
        got = str(int(answer))
    except ValueError:
        # Giữ kết quả xác định cả khi chuỗi vượt giới hạn chuyển số của Python.
        digits = "".join(str(decimal(digit)) for digit in answer.removeprefix("-"))
        got = digits.lstrip("0") or "0"
        if answer.startswith("-") and got != "0":
            got = "-" + got

    if got != expected:
        return {"pass": False, "reason": f"wrong: got {got}, expected {expected}"}
    return {"pass": True, "reason": "correct"}
