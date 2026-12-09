"""Follow-up counts run after the main result, to explain it. Not part of the
pre-written rules; reported separately as follow-ups.
Run: python -I analysis/followups.py
"""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from xes import read_log  # noqa: E402

LOG = Path(__file__).parent.parent / "data" / "raw" / "DomesticDeclarations.xes.gz"
FINISH = ("Payment Handled", "Declaration REJECTED by EMPLOYEE")

cases = [c for c in read_log(LOG) if c["events"][0]["time:timestamp"].year == 2018]
names = [[e["concept:name"] for e in c["events"]] for c in cases]

before_resubmission = collections.Counter(
    n[i - 1] for n in names for i in range(1, len(n)) if n[i] == "Declaration SUBMITTED by EMPLOYEE"
)
print("2018: event just before each resubmission", before_resubmission.most_common())
print("2018: submissions per case", sorted(collections.Counter(n.count("Declaration SUBMITTED by EMPLOYEE") for n in names).items()))
print("2018: who performs the payment steps", collections.Counter(
    (e["concept:name"], e["org:resource"]) for c in cases for e in c["events"]
    if e["concept:name"] in ("Request Payment", "Payment Handled")).most_common())
print("2018: last event of unfinished cases", collections.Counter(n[-1] for n in names if n[-1] not in FINISH).most_common())
