# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): `NhomDung`
- Lớp: `L3B`
- Nơi nộp: [Repo Lab 19 của nhóm](https://github.com/quanggpham/K5-L3B-Track3-DAY19-NhomDung-SyntheticDatasetLab)
- Task nhóm chọn: Bài toán chữ nhiều bước về nhập, bán và chia hàng, có đáp án số nguyên.

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Nguyễn Trọng Khiêm | 2A202604109 | A · Environment + Verifier |
|   2 | Phạm Quang Dũng | 2A202603896 | B · Pipeline sinh + Dataset + README |
|   3 |           |      |     |

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## NguyenTrongKhiem-2A202604109

### Phần việc phụ trách

Environment, verifier, lời giải tham chiếu và test trong [`contract_env.py`](contract_env.py), [`env.py`](env.py), [`verifier.py`](verifier.py), [`solver_ref.py`](solver_ref.py) và [`tests/test_environment_verifier.py`](tests/test_environment_verifier.py).

### Đóng góp cụ thể

- `reset(seed)` tạo lại cùng đề và đáp án cho cùng seed. Ba biến thể dùng hàng nhập lẻ, hàng nhập theo thùng hoặc thêm bước để riêng hàng mẫu. Số liệu được sinh để phép chia luôn hết. Solver tính lại đáp án từ số liệu trong đề.
- Verifier lấy dòng `ANSWER:` cuối cùng, kiểm tra kiểu số nguyên và so với đáp án. Ở seed `2`, ca thử lừa dùng `ANSWER: 10` ở dòng đầu và `ANSWER: 11` ở dòng sau. Verifier lấy `11` và trả `FAIL` với lý do `wrong: got 11, expected 10`.
- Pilot `qwen2.5:1.5b` đạt 22/40. Dataset chính có 21/27 đề với cả PASS và FAIL. Bản hiện tại giữ luật chấm theo `ANSWER:` để kết quả có thể tái lập từ output đã lưu.
- Dùng Codex hỗ trợ triển khai, viết test, rà pipeline.

### Bằng chứng

- Commit contract `46a49f9` và commit Environment + Verifier `1967f64`.
- `python -X utf8 -B -W error -m unittest discover -s tests -v` chạy 12 test. Bộ test đối chiếu đáp án với solver trên 300 seed.
- `python -X utf8 -B filter.py` và `python -X utf8 -B stats.py` chấm lại dataset chính từ [`data/raw.jsonl`](data/raw.jsonl). Kết quả có 108 lượt, giữ 50 và loại 58. Các lệnh kiểm tra phần A dùng output đã lưu.

## PhamQuangDung-2A202603896

### Phần việc phụ trách

Phần 2 (sinh, chấm, lọc) và README: [`contract_data.py`](contract_data.py), [`run.py`](run.py), [`filter.py`](filter.py), [`stats.py`](stats.py), thư mục [`data/`](data/) và [`README.md`](README.md).

### Đóng góp cụ thể

- Chốt prompt và format bản ghi thô trong `contract_data.py`. Prompt sửa hai lần. Bản đầu để câu dặn và `ANSWER:` chung một dòng, model 3B chép cả câu dặn nên verifier trả `no answer found`. Bản thứ hai làm 3B bỏ hẳn phần giải, trả `ANSWER: 48` rồi `78` trong khi đáp án là 67. Bản hiện tại yêu cầu giải từng bước trước rồi mới ghi dòng `ANSWER:`.
- Pilot seed 0–9, mỗi seed 4 lượt: `qwen2.5:3b` PASS 36/40, có 6/10 đề toàn PASS nên quá dễ. `qwen2.5:1.5b` PASS 22/40, có 8/10 đề vừa PASS vừa FAIL, nên nhóm chọn 1.5B.
- Lượt chính seed 10–36, `k=4`: sinh 108, giữ 50, loại 58. Lý do loại: 29 `wrong`, 21 `no answer found`, 8 `bad format`, 0 `stale task`. `filter.py` loại `stale task` khi đề sinh lại từ seed khác với đề trong bản ghi.
- Ca thử lừa tìm từ dữ liệu thật: model ghi thêm chữ sau dòng `ANSWER: 67` vẫn PASS, nhóm chấp nhận vì đáp số vẫn rõ. Model ghi `Đáp án: 44` bị chấm `no answer found`, nhóm giữ luật đã chốt và báo thêm tỉ lệ 50/79 trên các lượt có dòng `ANSWER:` hợp lệ. `ANSWER: １３` (chữ số toàn chiều rộng) vẫn PASS, chưa vá.
- Dùng Claude Code để điều phối và rà soát. Codex gpt-6.2-sol viết `contract_data.py`, `run.py`, `filter.py`, `stats.py` và README.

### Bằng chứng

- Commit `2d6241a` (contract dữ liệu), `da5f547` (sửa prompt), `a52c393` (pipeline sinh, lọc, thống kê), `db6e1ee` (dữ liệu pilot và lượt chính).
- Tính lại số liệu từ output đã lưu: `python -B filter.py` rồi `python -B stats.py` ra 108 lượt, giữ 50, loại 58, khớp [`data/stats.json`](data/stats.json).
- Sinh lại: `python run.py --start 10 --n 27 --k 4 --model qwen2.5:1.5b` cần Ollama cục bộ. Output có thể khác trên máy khác dù cùng seed, nên số trong README tính từ [`data/raw.jsonl`](data/raw.jsonl) đã commit.
- Chưa làm: chưa chấm tay mẫu nào để đo độ chính xác của verifier.
