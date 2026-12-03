# LAB 19 · Dataset bài toán tồn kho

Nhóm sinh các bài toán tồn kho nhiều bước bằng tiếng Việt. Mỗi bài hỏi số sản phẩm mỗi người nhận sau khi cửa hàng nhập thêm, bán bớt rồi chia đều. Đáp số nguyên cho phép nhóm chấm tự động và xem cùng một đề có lượt model làm đúng, có lượt làm sai.

Nguyễn Trọng Khiêm phụ trách environment và verifier. Phạm Quang Dũng phụ trách pipeline, dataset và README. Mục cá nhân của từng người nằm trong [`TEAM.md`](TEAM.md).

## Environment và verifier

`env.reset(seed)` trả lại cùng đề với cùng seed, gồm `task_id` dạng `inventory-v1-{seed}`, `seed`, `question`, `answer` và các số liệu của bài. Nhóm dùng `seed % 3` để chọn độ khó. Nhóm chọn trước số sản phẩm mỗi người nhận rồi tính ngược số đã bán, nên phép chia cuối luôn chia hết.

Environment chỉ có một bước. Action là toàn bộ câu trả lời của model cho prompt dựng từ `question`. Không có `step` nhiều lượt, không có tool. Verifier chấm ngay trên câu trả lời đó.

`verifier.py` đọc dòng riêng `ANSWER:` cuối cùng, bỏ khoảng trắng hai đầu và chấp nhận cả chữ hoa lẫn chữ thường ở tiền tố. Đáp án phải khớp `-?\d+`. Verifier có bốn lý do chấm.

- `correct` (PASS) khi đáp số bằng `task["answer"]`.
- `wrong: got X, expected Y` (FAIL) khi đáp số nguyên sai.
- `no answer found` (FAIL) khi thiếu dòng `ANSWER:` hoặc phần đáp án rỗng.
- `bad format: expected an integer` (FAIL) khi phần đáp án sai kiểu.

Verifier chỉ chấm đáp số, không chấm các bước. Trong `data/kept.jsonl`, seed 32, `run_idx=0` ghi nhầm `1. 225 × 9 = 2025` ở phần giải lại dù tồn kho ban đầu là `9 × 25 = 225`. Lượt này vẫn PASS với `ANSWER: 2`.

## Kết quả

Lượt chính ngày 2026-12-03 dùng Ollama cục bộ với `qwen2.5:1.5b`, `temperature=0.7`, `num_predict=400`, seed 10–36, `k=4`. Bản model trên máy hiện báo `Q4_K_M` qua `ollama show`. Seed gửi Ollama là `seed * 1000 + run_idx` (`run.py`). Nhóm chạy bằng CPU laptop Intel Core i7-1260P. Máy có đồ họa Intel Iris Xe và không có GPU NVIDIA.

| Lượt sinh | Giữ (PASS) | Loại (FAIL) | Tỉ lệ PASS | PASS trong số lượt có dòng `ANSWER:` hợp lệ |
| ---: | ---: | ---: | ---: | ---: |
| 108 | 50 | 58 | 50/108 (46,30%) | 50/79 (63,29%) |

| Độ khó | Biến thể trong `env.py` | Lượt | PASS | Tỉ lệ PASS |
| ---: | --- | ---: | ---: | ---: |
| 0 | Nhập thêm một lô sản phẩm lẻ | 36 | 27 | 75,00% |
| 1 | Nhập thêm nhiều thùng | 36 | 13 | 36,11% |
| 2 | Nhập thêm nhiều thùng và để riêng sản phẩm làm mẫu | 36 | 10 | 27,78% |

Trong 58 lượt bị loại, 29 lượt có đáp số sai (`wrong`), 21 lượt thiếu đáp án theo mẫu (`no answer found`), 8 lượt sai kiểu (`bad format`) và 0 lượt `stale task` từ `filter.py`. Có 8 lượt ghi đúng đáp số ở dòng cuối nhưng thiếu tiền tố `ANSWER:`. Cả 8 thuộc nhóm `no answer found`.

Có 21/27 đề có cả PASS lẫn FAIL, 2 đề PASS cả 4 lượt và 4 đề FAIL cả 4 lượt. `solver_ref.py` giải đúng cả 4 đề toàn FAIL (seed 10, 11, 13, 17).

Pilot dùng seed 0–9, mỗi seed 4 lượt. `qwen2.5:3b` PASS 36/40 (90%), có 6 đề toàn PASS và 4/10 đề có cả PASS lẫn FAIL.
`qwen2.5:1.5b` PASS 22/40 (55%), có 8/10 đề có cả PASS lẫn FAIL, nên nhóm chọn 1.5B cho lượt chính.
Ở lần thử trước pilot, nhóm thấy 3B trả lời chỉ một dòng. Commit `da5f547` đổi prompt để yêu cầu trình bày từng phép tính trước dòng đáp án.

## Mẫu bị loại

Các mẫu dưới đây lấy từ `data/rejected.jsonl`.

- Seed 12, `run_idx=3`, `no answer found`. Dòng `Đáp án: 44` đúng số nhưng thiếu tiền tố `ANSWER:`.
- Seed 18, `run_idx=2`, `bad format: expected an integer`. Dòng `ANSWER: 3.1` là số thập phân sau khi model lấy nhầm số hàng còn lại.
- Seed 11, `run_idx=3`, `wrong: got 7, expected 67`. Model tính `709 / 10 = 70.9` rồi chia thêm cho 10 để lấy số nguyên mà nó gọi là gần nhất, ra `ANSWER: 7`.
- Seed 23, `run_idx=2`, `wrong: got 26, expected 41`. Model tính `-317 / 12 = -26.416... = -26 (trunc)`, cắt phần lẻ rồi bỏ dấu âm ở `ANSWER: 26`.
- Seed 32, `run_idx=3`, `no answer found`. Model quên trừ hàng làm mẫu. Dòng cuối là `Vậy, mỗi người nhận 3.2 sản phẩm.`

## Thử verifier

Nhóm chạy lại các ca dưới đây trực tiếp với `verify()`. Ký hiệu `\n` là xuống dòng.

| Ca thử | Verdict | Quyết định |
| --- | --- | --- |
| Rỗng, thiếu dòng đáp án, `Kết quả là ANSWER: 12`, `**ANSWER:** 13`, `- ANSWER: 13`, hoặc dòng `ANSWER:` cuối rỗng | FAIL `no answer found` | Giữ quy tắc dòng riêng. |
| Dòng `ANSWER:` chứa `1,000`, `1.000`, `12.0`, `12 đồng`, `6*2`, `+12` hoặc `**13**` | FAIL `bad format: expected an integer` | Giữ kiểu số nguyên đã chốt. |
| `ANSWER: 12\nANSWER: 13` và chiều ngược lại, với đáp số 12 | FAIL `wrong: got 13, expected 12` và PASS `correct` | Giữ quy tắc lấy dòng `ANSWER:` cuối. |
| `ANSWER: 67` rồi lặp lại hướng dẫn về định dạng, pilot 3B seed 0, `run_idx=2` | PASS `correct` | Chấp nhận văn bản phía sau. Đáp số vẫn rõ. Thay 67 bằng 68, giữ dòng hướng dẫn, vẫn FAIL `wrong`. |
| `Đáp án: 44` với đáp số 44 | FAIL `no answer found` | Giữ tiền tố đã chốt trước khi sinh và báo cả hai tỉ lệ PASS. |
| `ANSWER: １３` với đáp số 13 | PASS `correct` | `\d` nhận chữ số Unicode. Nhóm chưa quyết định có chặn dạng toàn chiều rộng hay không. |
| `aNsWeR: 0012` kèm khoảng trắng với đáp số 12 | PASS `correct` | Giữ cách đọc số có số 0 ở đầu. |
| `6 * 2 = 20\nANSWER: 12` với đáp số 12 | PASS `correct` | Verifier chỉ chấm đáp số. |

## Giới hạn

Lượt chính có một mẫu bài toán, một model, `k=4` và chỉ chạy CPU. PASS gộp yêu cầu về định dạng và đáp số. `verifier.py` bỏ qua các bước giải, nên một mẫu được giữ vẫn có thể có bước sai. Nhóm chưa làm kiểm tra thủ công trên một mẫu các phán quyết để đo độ chính xác của verifier. Ollama có thể sinh output khác trên máy khác dù dùng cùng seed. Dùng `data/raw.jsonl` đã commit để tính lại đúng các số trên.

## Chạy lại

Chạy từ thư mục gốc. Bộ test chạy bằng `python -B -m unittest discover -s tests -v` (12 test PASS với Python 3.12).

Để sinh lại lượt chính, chạy Ollama cục bộ với model `qwen2.5:1.5b` đã tải. Các lệnh PowerShell bên dưới ghi vào một thư mục tạm mới.

```powershell
$regen = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid())
python -B run.py --model qwen2.5:1.5b --start 10 --n 27 --k 4 --temperature 0.7 --num-predict 400 --out "$regen/raw.jsonl"
python -B filter.py --raw "$regen/raw.jsonl" --kept "$regen/kept.jsonl" --rejected "$regen/rejected.jsonl"
python -B stats.py --kept "$regen/kept.jsonl" --rejected "$regen/rejected.jsonl" --out "$regen/stats.json"
```

Để tính lại các số đã công bố, chạy hai lệnh Python sau. Cả ba tệp kết quả khớp bản checkout. So với blob Git, `stats.json` chỉ khác ký tự xuống dòng (CRLF trên Windows, LF trong Git).

```powershell
$check = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid())
python -B filter.py --raw data/raw.jsonl --kept "$check/kept.jsonl" --rejected "$check/rejected.jsonl"
python -B stats.py --kept "$check/kept.jsonl" --rejected "$check/rejected.jsonl" --out "$check/stats.json"
```

## Tệp chính

- `env.py` sinh đề và đáp số theo seed.
- `verifier.py` chấm đáp số trong output.
- `solver_ref.py` tính đáp số từ các số liệu của đề.
- `contract_env.py` định nghĩa `Task` và `Verdict`.
- `contract_data.py` định nghĩa prompt và bản ghi thô.
- `run.py` gọi Ollama và lưu từng lượt sinh.
- `filter.py` chấm lại dữ liệu thô và tách hai tập.
- `stats.py` đếm theo lý do, độ khó và đề.
- `tests/test_environment_verifier.py` kiểm tra sinh đề, solver và verifier.
- `data/` chứa raw, kept, rejected và stats của lượt chính và hai pilot (`pilot_*` cho 3B, `pilot15_*` cho 1.5B).
- `TEAM.md` có thông tin nhóm và mục cá nhân của từng thành viên.

Nhóm dùng Claude Code để điều phối và rà soát. Codex gpt-6.2-sol viết `contract_data.py`, `run.py`, `filter.py`, `stats.py` và README này. Mỗi thành viên ghi phần dùng AI của mình trong `TEAM.md`.
