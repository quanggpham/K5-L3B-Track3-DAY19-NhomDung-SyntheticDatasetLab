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
|   2 | Phạm Quang Dũng |      | B · Pipeline sinh + Dataset + README |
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

## HoVaTen-MSSV

### Phần việc phụ trách

Phần 1 (environment, verifier) hay phần 2 (sinh, chấm, lọc), và file nào.

### Đóng góp cụ thể

Task làm gì và verifier kiểm điều kiện nào. Ca đã thử lừa: verifier chấm gì, vá thế nào nếu lách được. Nếu phụ trách dataset: sinh bao nhiêu, giữ bao nhiêu, vì sao loại. Nếu dùng AI coding assistant, ghi một dòng ở đây và trong README.

### Bằng chứng

Đường dẫn file hoặc mã commit. Một lệnh hoặc một lần chạy người khác tính lại được (số sinh, số giữ, số loại). Phần chưa chạy: ghi đúng tình trạng trong mục này và trong README.
