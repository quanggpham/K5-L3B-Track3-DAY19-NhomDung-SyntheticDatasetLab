r"""Hợp đồng giữa environment, verifier và pipeline sinh dữ liệu.

`env.reset(seed: int) -> Task` trả cùng task khi gọi lại với cùng seed.
`contract_data.build_prompt(task)` đọc `question`. Khi lưu một lượt sinh,
`contract_data.make_raw_record(...)` lấy `task_id` và `seed` từ task.
`answer` phục vụ việc chấm. Để chấm lại một dòng raw, tái tạo task bằng
`env.reset(record["seed"])` rồi truyền task cùng `record["output"]` vào verifier.

`verifier.verify(task: Task, output: str) -> Verdict` nhận task gốc và
output thô của model. Verifier lấy dòng riêng `ANSWER:` cuối cùng, không
phân biệt hoa thường, rồi bỏ khoảng trắng hai đầu phần đáp án.

- Thiếu dòng `ANSWER:` hoặc đáp án rỗng: `no answer found`.
- Đáp án phải khớp toàn bộ mẫu `^-?\d+$`. Sai định dạng: `bad format: ...`.
- Số nguyên khác đáp án: `wrong: got X, expected Y`.
- Số nguyên đúng: `correct`.

Ví dụ nối với contract dữ liệu:

>>> from contract_data import build_prompt, make_raw_record
>>> task = Task(
...     task_id="inventory-example",
...     seed=0,
...     question=(
...         "Có 8 hộp, mỗi hộp 12 món. Nhập thêm 16 món rồi bán 28 món. "
...         "Chia đều số món còn lại cho 7 người. Mỗi người nhận bao nhiêu món?"
...     ),
...     answer=12,
... )
>>> prompt = build_prompt(task)
>>> task["question"] in prompt and "ANSWER: <số nguyên>" in prompt
True
>>> prompt == build_prompt({"question": task["question"]})
True
>>> output = "Còn 84 món, chia đều cho 7 người.\nANSWER: 12"
>>> record = make_raw_record(
...     task, run_idx=0, model="example", prompt=prompt, output=output,
... )
>>> record == {
...     "task_id": task["task_id"], "seed": task["seed"], "run_idx": 0,
...     "model": "example", "prompt": prompt, "output": output,
... }
True

Kết quả verifier kỳ vọng cho cùng task:

>>> expected = {
...     output: {"pass": True, "reason": "correct"},
...     "ANSWER: 13": {"pass": False, "reason": "wrong: got 13, expected 12"},
... }
>>> task.keys() == Task.__required_keys__
True
>>> all(verdict.keys() == Verdict.__required_keys__ for verdict in expected.values())
True
"""

from typing import TypedDict


class Task(TypedDict):
    task_id: str
    seed: int
    question: str
    answer: int


Verdict = TypedDict("Verdict", {"pass": bool, "reason": str})
