"""Quy ước prompt và dữ liệu thô cho bài toán chữ nhiều bước.

Model có thể trình bày lời giải trước dòng riêng `ANSWER: <số nguyên>`.
Verifier lấy dòng ANSWER: cuối cùng, không phân biệt hoa thường, và bỏ
khoảng trắng hai đầu. Thiếu dòng hoặc đáp án rỗng là `no answer found`.
Đáp án chỉ gồm chữ số, có thể có dấu `-` ở đầu. Dấu phân cách hàng nghìn,
số thập phân, đơn vị, chữ và biểu thức đều là `bad format`.
Sai giá trị số nguyên trả về `wrong: got X, expected Y`.
"""

import json
from pathlib import Path


PROMPT_TEMPLATE = """Giải bài toán sau. Có thể dùng dấu - ở đầu đáp án nếu kết quả âm.

{question}

Trình bày lời giải từng bước, mỗi phép tính một dòng.
Sau khi giải xong, viết dòng cuối cùng theo đúng mẫu sau (dòng này chỉ chứa nội dung đó):
ANSWER: <số nguyên>
Đáp án chỉ gồm chữ số, không dấu phân cách hàng nghìn, không đơn vị, không số thập phân, không in đậm."""

RAW_FIELDS = ("task_id", "seed", "run_idx", "model", "prompt", "output")


def build_prompt(task: dict) -> str:
    # Person A's reset() must provide the "question" key.
    return PROMPT_TEMPLATE.format(question=task["question"])


def make_raw_record(
    task: dict, run_idx: int, model: str, prompt: str, output: str
) -> dict:
    values = (task["task_id"], task["seed"], run_idx, model, prompt, output)
    return dict(zip(RAW_FIELDS, values))


def append_jsonl(path: str | Path, record: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_jsonl(path: str | Path) -> list[dict]:
    with Path(path).open(encoding="utf-8") as file:
        return [json.loads(line) for line in file]
