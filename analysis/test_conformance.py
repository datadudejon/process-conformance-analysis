import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from datetime import datetime, timedelta  # noqa: E402
from conformance import LENIENT_TRANSITIONS, first_deviation, score, timings  # noqa: E402

SUB = "Declaration SUBMITTED by EMPLOYEE"
ADM_A = "Declaration APPROVED by ADMINISTRATION"
ADM_R = "Declaration REJECTED by ADMINISTRATION"
BO_A = "Declaration APPROVED by BUDGET OWNER"
SUP_A = "Declaration FINAL_APPROVED by SUPERVISOR"
SUP_R = "Declaration REJECTED by SUPERVISOR"
EMP_R = "Declaration REJECTED by EMPLOYEE"
REQ, PAY = "Request Payment", "Payment Handled"
PRE_A = "Declaration APPROVED by PRE_APPROVER"


class Rules(unittest.TestCase):
    def test_full_path_with_budget_owner(self):
        self.assertIsNone(first_deviation([SUB, ADM_A, BO_A, SUP_A, REQ, PAY]))

    def test_budget_owner_is_supervisor(self):
        self.assertIsNone(first_deviation([SUB, ADM_A, SUP_A, REQ, PAY]))

    def test_rejected_then_resubmitted(self):
        self.assertIsNone(first_deviation([SUB, ADM_R, SUB, ADM_A, SUP_A, REQ, PAY]))

    def test_rejected_then_employee_gives_up(self):
        self.assertIsNone(first_deviation([SUB, ADM_A, SUP_R, EMP_R]))

    def test_employee_rejects_then_resubmits_is_not_covered(self):
        self.assertEqual(first_deviation([SUB, ADM_R, EMP_R, SUB, ADM_A, SUP_A, REQ, PAY]),
                         "after the employee's rejection: employee submitted")

    def test_skipping_administration(self):
        self.assertEqual(first_deviation([SUB, SUP_A, REQ, PAY]), "after a submission: supervisor gave final approval")

    def test_unnamed_step_is_skipped(self):
        # The pre-approver isn't named in the description, so it is skipped.
        # The case still fails because administration never approved.
        self.assertEqual(first_deviation([SUB, PRE_A, SUP_A, REQ, PAY]),
                         "after a submission: supervisor gave final approval")

    def test_unnamed_step_does_not_change_a_valid_path(self):
        self.assertIsNone(first_deviation([SUB, ADM_A, PRE_A, SUP_A, REQ, PAY]))

    def test_payment_without_request(self):
        self.assertEqual(first_deviation([SUB, ADM_A, SUP_A, PAY]), "after final approval: payment made")

    def test_unfinished(self):
        self.assertEqual(first_deviation([SUB, ADM_A]), "ends after administration's approval")

    def test_lenient_allows_hand_back(self):
        self.assertIsNone(first_deviation([SUB, ADM_R, EMP_R, SUB, ADM_A, SUP_A, REQ, PAY], LENIENT_TRANSITIONS))

    def test_lenient_allows_hand_back_right_after_submitting(self):
        self.assertIsNone(first_deviation([SUB, EMP_R, SUB, ADM_A, SUP_A, REQ, PAY], LENIENT_TRANSITIONS))

    def test_lenient_still_flags_payment_without_request(self):
        self.assertEqual(first_deviation([SUB, ADM_A, SUP_A, PAY], LENIENT_TRANSITIONS),
                         "after final approval: payment made")



def case(*steps):
    """steps: (label, days after the start)."""
    t0 = datetime(2018, 1, 1)
    return {"attributes": {}, "events": [{"concept:name": n, "time:timestamp": t0 + timedelta(days=d)} for n, d in steps]}


class Timing(unittest.TestCase):
    def test_durations(self):
        c = case((SUB, 0), (ADM_R, 1), (SUB, 3), (ADM_A, 4), (BO_A, 12), (SUP_A, 13), (REQ, 13), (PAY, 15))
        t = timings([c])
        # Final approval is measured from the last submission before it.
        self.assertEqual(t["submission_to_final_approval"]["median_days"], 10.0)
        self.assertEqual(t["budget_owner_wait"]["median_days"], 8.0)
        self.assertEqual(t["budget_owner_wait"]["over_7_days"], 1)
        # Payment is measured from the first submission.
        self.assertEqual(t["submission_to_payment"]["median_days"], 15.0)

    def test_finished_filter(self):
        done = case((SUB, 0), (ADM_A, 1), (SUP_A, 2), (REQ, 2), (PAY, 3))
        open_case = case((SUB, 0), (ADM_A, 1))
        result = score([done, open_case])
        self.assertEqual((result["finished"], result["not_finished"], result["follows_written_process"]), (1, 1, 1))


if __name__ == "__main__":
    unittest.main()
