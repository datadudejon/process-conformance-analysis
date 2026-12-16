"""Follow-up counts run after the main result, to explain it. Not part of the
pre-written rules; reported separately as follow-ups. Writes results/followups.json.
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
import json  # noqa: E402
import statistics  # noqa: E402
from conformance import LENIENT_TRANSITIONS, first_deviation  # noqa: E402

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

# The two readings of the rejection rule. The strict one is the pre-registered
# result in results.json. The lenient one treats the employee's rejection as a
# hand-back, as written up in docs/findings.md.
finished = [c for c in cases if c["events"][-1]["concept:name"] in FINISH]
labels_of = lambda c: [e["concept:name"] for e in c["events"]]
strict = sum(first_deviation(labels_of(c)) is None for c in finished)
lenient_rows = [(c, first_deviation(labels_of(c), LENIENT_TRANSITIONS)) for c in finished]
lenient = sum(reason is None for _, reason in lenient_rows)
print(f"\nstrict reading: {strict} of {len(finished)} finished ({strict/len(finished):.1%})")
print(f"lenient reading: {lenient} of {len(finished)} finished ({lenient/len(finished):.1%})")
for reason, n in collections.Counter(r for _, r in lenient_rows if r).most_common():
    print(f"   {n:5d}  {reason}")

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

# --- Written down for docs/findings.md -----------------------------------
OUT = Path(__file__).parent.parent / "results" / "followups.json"


def hours_between(a, b):
    return (b - a).total_seconds() / 3600


terminal = [c for c in finished if labels_of(c)[-1] == "Declaration REJECTED by EMPLOYEE"]
terminal_gaps = []
for c in terminal:
    ev = c["events"]
    rej = [i for i in range(len(ev) - 1) if ev[i]["concept:name"] in REJ]
    if rej:
        terminal_gaps.append(hours_between(ev[rej[-1]]["time:timestamp"], ev[-1]["time:timestamp"]))

payments = [c for c in cases if labels_of(c)[-1] == "Payment Handled"]
pay_clock = collections.Counter(c["events"][-1]["time:timestamp"].strftime("%H:%M") for c in payments)
lenient_devs = [(c, reason) for c, reason in lenient_rows if reason]


def days_after_final_approval(c):
    ev = c["events"]
    final = max(i for i, e in enumerate(ev) if e["concept:name"] == "Declaration FINAL_APPROVED by SUPERVISOR")
    return round((ev[-1]["time:timestamp"] - ev[final]["time:timestamp"]).total_seconds() / 86400)


fail_both = []
for c, reason in lenient_devs:
    entry = {"id": c["attributes"]["id"], "where": reason, "steps": labels_of(c)}
    if reason == "after final approval: payment made":
        entry["days_from_final_approval_to_payment"] = days_after_final_approval(c)
    fail_both.append(entry)


def reading(n):
    return {
        "follows": n,
        "deviates": len(finished) - n,
        "share_of_finished": round(n / len(finished), 4),
        "share_of_all_2018_cases": round(n / len(cases), 4),
    }


followups = {
    "year": 2018,
    "note": "Follow-ups, not part of the pre-registered rules. The strict reading is results/results.json; everything here explains it.",
    "readings": {
        "strict": {
            "rule": "the employee's rejection ends the case",
            **reading(strict),
        },
        "lenient": {
            "rule": "the employee's rejection is a hand-back: it may end the case, be followed by a resubmission, or come straight after the employee's own submission",
            **reading(lenient),
        },
    },
    "lenient_deviations": [
        {"where": k, "cases": v, "ids": [c["attributes"]["id"] for c, r in lenient_devs if r == k]}
        for k, v in collections.Counter(r for _, r in lenient_devs).most_common()
    ],
    "fail_under_both_readings": fail_both,
    "employee_rejection": {
        "employee_rejections_total": len(emp),
        "cases_ending_on_it": len(terminal),
        "submissions_per_ending_case": {
            str(k): v for k, v in sorted(collections.Counter(
                labels_of(c).count("Declaration SUBMITTED by EMPLOYEE") for c in terminal).items())
        },
        "hours_from_approver_rejection": {
            "cases": len(terminal_gaps),
            "median": round(statistics.median(terminal_gaps), 1),
            "max": round(max(terminal_gaps), 1),
        },
    },
    "resubmissions": {
        "total": sum(before_resubmission.values()),
        "after_an_employee_rejection": before_resubmission["Declaration REJECTED by EMPLOYEE"],
        "after_administration_rejection": before_resubmission["Declaration REJECTED by ADMINISTRATION"],
        "after_budget_owner_rejection": before_resubmission["Declaration REJECTED by BUDGET OWNER"],
        "after_supervisor_rejection": before_resubmission["Declaration REJECTED by SUPERVISOR"],
        "after_a_step_the_description_does_not_name": before_resubmission["Declaration FOR_APPROVAL by ADMINISTRATION"],
        "hours_after_an_employee_rejection": {
            "cases": len(regaps),
            "median": round(statistics.median(regaps), 1),
            "max": round(max(regaps), 1),
            "over_1_day": sum(h > 24 for h in regaps),
            "over_7_days": sum(h > 168 for h in regaps),
        },
    },
    "payment_timestamps": {
        "cases_with_payment": len(payments),
        "at_17_31": pay_clock["17:31"],
        "on_a_weekend": sum(c["events"][-1]["time:timestamp"].weekday() >= 5 for c in payments),
    },
}
OUT.write_text(json.dumps(followups, indent=2), encoding="utf-8")
print("\nwrote", OUT)
