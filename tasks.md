# Phân công LAB 19

| Vai | Người | Phụ trách | File sở hữu |
|---|---|---|---|
| **A** | Nguyễn Trọng Khiêm | Environment + Verifier | `env.py`, `verifier.py`, `solver_ref.py`, `tests/` |
| **B** | Phạm Quang Dũng | Pipeline sinh + Dataset + README | `run.py`, `filter.py`, `stats.py`, `data/`, `README.md` |

Interface chung chia đôi: `contract_env.py` (A viết, B duyệt) và `contract_data.py` (B viết, A duyệt). `TEAM.md`: mỗi người chỉ sửa mục cá nhân của mình, A điền bảng thành viên.

## Quy ước

- Không sửa file của người kia. Cần đổi gì thì nhắn để người sở hữu sửa.
- Commit nhỏ, `git pull --rebase` trước khi push.
- Output thô của model (`data/raw.jsonl`) lưu tách khỏi kết quả chấm. Verifier đổi thì chỉ chạy lại `filter.py`, không gọi lại model.
- Mọi con số trong README phải ra từ một lệnh chạy lại được.

## Interface (chốt trước phút 10)

**`contract_env.py`, A viết:** env và verifier sinh ra và đọc những gì

```python
def reset(seed: int) -> dict:                 # {"task_id", "seed", "question", ...dữ liệu task}
# bắt buộc có "question" (đề bài dạng chữ): build_prompt() của B đọc khoá này
def verify(task: dict, output: str) -> dict:  # {"pass": bool, "reason": str}
```

**`contract_data.py`, B viết:** model nhận gì, trả gì, lưu ra sao

```python
PROMPT_TEMPLATE = "...{task}...Trả lời theo dạng: ANSWER: <đáp án>"
# một dòng data/raw.jsonl: {task_id, seed, run_idx, model, prompt, output}
```

Chỗ hai phần chạm nhau: **format output trong prompt của B phải đúng là thứ `verify()` của A parse được.** Đã chốt như sau, ai muốn đổi phải báo người kia:

### Format output (đã chốt)

1. Model được suy nghĩ tự do. Đáp án nằm trên **một dòng riêng** dạng `ANSWER: <đáp án>`.
2. Verifier lấy dòng `ANSWER:` **cuối cùng** (không phân biệt hoa thường), bỏ khoảng trắng hai đầu.
3. Không có dòng `ANSWER:` hoặc đáp án rỗng → FAIL, reason `"no answer found"`.
4. Đáp án sai kiểu (ví dụ cần số mà ra chữ) → FAIL, reason `"bad format: ..."`. Đáp án đúng kiểu nhưng sai → FAIL, reason nói rõ sai ở đâu.
5. Verifier để chặt trước. Chỉ nới khi xem mẫu bị loại thấy model trả lời đúng mà FAIL vì format, và mỗi lần nới phải ghi vào README.
6. **Kiểu đáp án: số nguyên.** Task là bài toán chữ nhiều bước, env phải đảm bảo đáp án đúng luôn là số nguyên (các phép chia đều chia hết).
   - Hợp lệ: chỉ gồm chữ số, có thể có dấu `-` ở đầu (regex `^-?\d+$`). Ví dụ `42`, `-3`, `150000`.
   - Sai format → FAIL `"bad format: ..."`: có dấu phân cách hàng nghìn (`1,000`, `1.000`), số thập phân (`42.0`), có đơn vị (`42 đồng`), có chữ hay biểu thức (`6*7`).
   - Không nhận `1.000` vì tiếng Việt hiểu là một nghìn còn tiếng Anh hiểu là 1, quá mập mờ. Nếu thấy model hay trả lời đúng mà bị loại vì format thì mới bàn chuyện nới.
   - Đúng format → so bằng `int(answer) == task["answer"]`. Sai thì reason ghi `"wrong: got X, expected Y"`.

Dòng cuối prompt của B (copy nguyên văn):

```
Trình bày lời giải từng bước, mỗi phép tính một dòng.
Sau khi giải xong, viết dòng cuối cùng theo đúng mẫu sau (dòng này chỉ chứa nội dung đó):
ANSWER: <số nguyên>
Đáp án chỉ gồm chữ số, không dấu phân cách hàng nghìn, không đơn vị, không số thập phân, không in đậm.
```

## Timeline

### Phút 0–10 · Cả hai
- [x] Chọn task: **bài toán chữ nhiều bước, đáp án số nguyên**
- [x] Chốt format output (mục "Format output (đã chốt)")
- [x] Ghi task vào `TEAM.md`
- [x] **A** viết `contract_env.py`
- [ ] **B** viết `contract_data.py`, rồi dựng model (Ollama / Colab / free tier), chạy thử 1 prompt
- [ ] Duyệt chéo hai file contract, commit

### Phút 10–45 · Song song
**A**
- [x] `reset(seed)`: sinh task, cùng seed ra cùng task
- [x] `verify()`: PASS/FAIL kèm lý do cụ thể
- [x] `solver_ref.py`: lời giải tham chiếu, chứng minh task giải được
- [x] Test: lời giải đúng → PASS, vài output sai rõ ràng → FAIL
- [x] Push env + verifier v1

**B**
- [ ] Stub `reset`/`verify` giả để code pipeline trước
- [ ] `run.py`: N task × k lượt → `data/raw.jsonl`
- [ ] `filter.py`: đọc raw, gọi `verify()` → `data/kept.jsonl`, `data/rejected.jsonl` (có `reason`)
- [ ] `stats.py`: số sinh / giữ / loại, pass rate, tỉ lệ task có cả PASS lẫn FAIL
- [ ] Nháp khung README

### Phút 45–75 · Song song
**A**
- [x] Xem pass rate pilot, chỉnh độ khó nếu *p* quá cao hoặc quá thấp
- [ ] Vá các lỗ hổng B tìm được, mỗi lỗ hổng thêm một test
- [ ] Viết đoạn "verifier kiểm gì + ca đã thử lừa + cách vá" gửi B

**B**
- [ ] Pilot 10 task × 4 lượt với verifier thật, báo *p* cho A
- [ ] Thử lừa verifier: output rỗng, chỉ ghi đáp án, sai format, đáp án đúng kèm rác, … ghi lại kết quả từng ca
- [ ] Chạy generate đủ số lượt với độ khó đã chốt

### Phút 75–95 · Song song
**A**
- [ ] Clone sạch, chấm lại từ dữ liệu thô và kiểm số khớp README
- [x] Viết mục cá nhân trong `TEAM.md`

**B**
- [ ] Chạy `filter.py` lần cuối với verifier cuối, chạy `stats.py`
- [ ] Chọn 3–5 mẫu bị loại kèm lý do cho README
- [ ] Hoàn thiện README: task, verifier kiểm gì, số liệu, đã thử lừa ra sao, giới hạn, lệnh chạy lại, ghi chú dùng AI coding assistant
- [ ] Viết mục cá nhân trong `TEAM.md`

### Phút 95–105 · Cả hai
- [ ] Đọc chéo README và `TEAM.md` của nhau
- [ ] Ghi rõ phần chưa chạy (nếu có) vào README
- [ ] Nộp (12:45–13:00)

## Dự phòng
- Đến phút 30 model vẫn chưa chạy → **B** đổi sang free tier API hoặc model nhỏ hơn, không cố sửa tiếp.
- Đến phút 50 verifier v1 chưa xong → **B** dùng stub chạy pilot để đo *p*, **A** tập trung cho xong verifier.
- Đến 12:30 README chưa xong → **A** ráp README, **B** chốt số liệu.
