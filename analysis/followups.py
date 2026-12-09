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

# --- Follow-ups added after review ---------------------------------------
import statistics  # noqa: E402
from conformance import TRANSITIONS, TOKENS, first_deviation  # noqa: E402

print("\nAll 8,260 2018 cases are used above unless stated.")

# Timestamps never go backwards within a case, and same-time ties.
backwards = sum(any(b["time:timestamp"] < a["time:timestamp"] for a, b in zip(c["events"], c["events"][1:])) for c in cases)
ties = sum(1 for c in cases for a, b in zip(c["events"], c["events"][1:])
           if a["time:timestamp"] == b["time:timestamp"] and a["concept:name"] != b["concept:name"])
print("cases with a timestamp going backwards:", backwards, "| same-time pairs of different steps:", ties)

# The employee's rejection: who records it, and how soon after the approver's rejection.
REJ = ("Declaration REJECTED by ADMINISTRATION", "Declaration REJECTED by BUDGET OWNER",
       "Declaration REJECTED by SUPERVISOR", "Declaration REJECTED by PRE_APPROVER", "Declaration REJECTED by MISSING")
emp = [e for c in cases for e in c["events"] if e["concept:name"] == "Declaration REJECTED by EMPLOYEE"]
print("employee rejection recorded by:", collections.Counter((e["org:resource"], e["org:role"]) for e in emp))
gaps = [(c["events"][i]["time:timestamp"] - c["events"][i - 1]["time:timestamp"]).total_seconds() / 3600
        for c in cases for i in range(1, len(c["events"]))
        if c["events"][i]["concept:name"] == "Declaration REJECTED by EMPLOYEE" and c["events"][i - 1]["concept:name"] in REJ]
print(f"hours from approver's rejection to employee's: n={len(gaps)} median={statistics.median(gaps):.1f} "
      f"under 1 min={sum(g < 1/60 for g in gaps)}")
regaps = [(c["events"][i]["time:timestamp"] - c["events"][i - 1]["time:timestamp"]).total_seconds() / 3600
          for c in cases for i in range(1, len(c["events"]))
          if c["events"][i]["concept:name"] == "Declaration SUBMITTED by EMPLOYEE"
          and c["events"][i - 1]["concept:name"] == "Declaration REJECTED by EMPLOYEE"]
print(f"hours from employee's rejection to resubmission: n={len(regaps)} median={statistics.median(regaps):.1f}")

# Share following the process if 'employee rejects, then resubmits' is allowed.
TRANSITIONS["ended"] = {"SUB": "submitted"}
finished = [c for c in cases if c["events"][-1]["concept:name"] in FINISH]
lenient = sum(first_deviation([e["concept:name"] for e in c["events"]]) is None for c in finished)
print(f"follows if reject-then-resubmit is allowed: {lenient} of {len(finished)} finished ({lenient/len(finished):.1%})")
TRANSITIONS["ended"] = {}

# Possible reroutes: no budget-owner step, time from administration approval to supervisor decision.
SUP = ("Declaration FINAL_APPROVED by SUPERVISOR", "Declaration REJECTED by SUPERVISOR")
no_bo = []
for c in cases:
    n = [e["concept:name"] for e in c["events"]]
    if any("BUDGET OWNER" in x for x in n):
        continue
    for i, x in enumerate(n):
        if x == "Declaration APPROVED by ADMINISTRATION" and i + 1 < len(n) and n[i + 1] in SUP:
            no_bo.append((c["events"][i + 1]["time:timestamp"] - c["events"][i]["time:timestamp"]).total_seconds() / 86400)
print(f"no budget-owner step, admin approval to supervisor decision: n={len(no_bo)} "
      f"median={statistics.median(no_bo):.1f}d over 7d={sum(d > 7 for d in no_bo)}")
print("  by whole day:", sorted(collections.Counter(min(int(d), 15) for d in no_bo).items()))

# One example trace from each departure group, to read by eye.
seen = set()
for c in finished:
    reason = first_deviation([e["concept:name"] for e in c["events"]])
    if reason and reason not in seen:
        seen.add(reason)
        print("\nEXAMPLE:", reason)
        for e in c["events"]:
            print("   ", e["time:timestamp"], e["org:resource"], e["concept:name"])
