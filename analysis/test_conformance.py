import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from conformance import first_deviation  # noqa: E402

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

    def test_unnamed_step(self):
        self.assertEqual(first_deviation([SUB, PRE_A, SUP_A, REQ, PAY]),
                         "a step the description doesn't name: " + PRE_A)

    def test_payment_without_request(self):
        self.assertEqual(first_deviation([SUB, ADM_A, SUP_A, PAY]), "after final approval: payment made")

    def test_unfinished(self):
        self.assertEqual(first_deviation([SUB, ADM_A]), "ends after administration's approval")


if __name__ == "__main__":
    unittest.main()
