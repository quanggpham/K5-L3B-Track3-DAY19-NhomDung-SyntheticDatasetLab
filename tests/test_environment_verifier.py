import unittest

from contract_data import build_prompt, make_raw_record
from contract_env import Task
from env import reset
from solver_ref import solve
from verifier import verify


class EnvironmentTests(unittest.TestCase):
    def test_reset_recreates_task(self):
        task = reset(2)
        reset(99)
        self.assertEqual(reset(2), task)

    def test_seed_two_matches_hand_calculation(self):
        task = reset(2)
        self.assertEqual(
            task["question"],
            "Một cửa hàng có 8 thùng hàng, mỗi thùng có 17 sản phẩm. "
            "Cửa hàng nhập thêm 2 thùng, mỗi thùng có 21 sản phẩm. "
            "Cửa hàng bán 98 sản phẩm. Cửa hàng để riêng 10 sản phẩm làm mẫu. "
            "Số sản phẩm còn lại được chia đều cho 7 người. "
            "Mỗi người nhận bao nhiêu sản phẩm?",
        )
        self.assertEqual(task["answer"], 10)  # (8 × 17 + 2 × 21 − 98 − 10) ÷ 7
        task["answer"] = 999
        self.assertEqual(solve(task), 10)

    def test_reference_solution_passes_for_generated_tasks(self):
        task_ids = set()
        for seed in range(-100, 200):
            with self.subTest(seed=seed):
                task = reset(seed)
                task_ids.add(task["task_id"])
                self.assertEqual(task["seed"], seed)
                self.assertGreater(task["sold"], 0)
                self.assertIs(type(task["answer"]), int)
                answer = solve(task)
                self.assertEqual(answer, task["answer"])
                self.assertEqual(
                    verify(task, f"ANSWER: {answer}"), {"pass": True, "reason": "correct"},
                )
        self.assertEqual(len(task_ids), 300)

    def test_reference_solver_rejects_uneven_division(self):
        task = reset(2)
        task["sold"] += 1
        with self.assertRaises(ValueError):
            solve(task)

    def test_data_contract_can_build_prompt_and_regrade_raw_output(self):
        task = reset(7)
        prompt = build_prompt(task)
        self.assertIn(task["question"], prompt)
        self.assertEqual(prompt, build_prompt({"question": task["question"]}))
        output = f"Tính số sản phẩm còn lại.\nANSWER: {solve(task)}"
        record = make_raw_record(task, run_idx=0, model="fixture", prompt=prompt, output=output)

        self.assertNotIn("answer", record)
        self.assertEqual(record["output"], output)
        rebuilt = reset(record["seed"])
        self.assertEqual(rebuilt["task_id"], record["task_id"])
        self.assertEqual(verify(rebuilt, record["output"]), {"pass": True, "reason": "correct"})


class VerifierTests(unittest.TestCase):
    def setUp(self):
        self.task = Task(task_id="fixture", seed=0, question="Đáp số là bao nhiêu?", answer=12)

    def test_accepts_final_answer_without_reasoning(self):
        self.assertEqual(verify(self.task, "ANSWER: 12"), {"pass": True, "reason": "correct"})

    def test_accepts_case_and_whitespace_variations(self):
        output = "Lời giải.\r\n  aNsWeR:  0012 \r\n"
        self.assertTrue(verify(self.task, output)["pass"])

    def test_accepts_negative_integer(self):
        self.task["answer"] = -3
        self.assertTrue(verify(self.task, "ANSWER: -3")["pass"])

    def test_missing_answer_or_empty_final_answer_fails(self):
        outputs = ("", "Bài giải có kết quả 12", "Kết quả là ANSWER: 12", "ANSWER: 12\nANSWER: ")
        for output in outputs:
            with self.subTest(output=output):
                self.assertEqual(
                    verify(self.task, output), {"pass": False, "reason": "no answer found"},
                )

    def test_invalid_integer_formats_fail(self):
        for answer in ("1,000", "1.000", "12.0", "12 đồng", "6*2", "+12", "12 xyz", "12 hoặc 13"):
            with self.subTest(answer=answer):
                self.assertEqual(
                    verify(self.task, f"ANSWER: {answer}"),
                    {"pass": False, "reason": "bad format: expected an integer"},
                )

    def test_earlier_correct_answer_does_not_override_final_answer(self):
        self.assertEqual(
            verify(self.task, "ANSWER: 12\nANSWER: 13"),
            {"pass": False, "reason": "wrong: got 13, expected 12"},
        )
        self.assertTrue(verify(self.task, "ANSWER: 13\nANSWER: 12")["pass"])

    def test_long_integer_outputs_get_a_verdict(self):
        self.assertTrue(verify(self.task, f"ANSWER: {'0' * 5000}12")["pass"])
        digits = "9" * 5000
        self.assertEqual(
            verify(self.task, f"ANSWER: {digits}"),
            {"pass": False, "reason": f"wrong: got {digits}, expected 12"},
        )
