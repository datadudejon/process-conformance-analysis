"""Check the BPIC 2020 Domestic Declarations log against the written process.

Implements docs/conformance_rules.md exactly. Writes results/results.json.
Run: python -I analysis/conformance.py
"""
import collections
import copy
import json
import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from xes import read_log, sha256  # noqa: E402

ROOT = Path(__file__).parent.parent
LOG = ROOT / "data" / "raw" / "DomesticDeclarations.xes.gz"
OUT = ROOT / "results" / "results.json"
EXPECTED_MD5 = "6a78c39491498363ce4788e0e8ca75ef"

TOKENS = {
    "Declaration SUBMITTED by EMPLOYEE": "SUB",
    "Declaration APPROVED by ADMINISTRATION": "ADM_A",
    "Declaration REJECTED by ADMINISTRATION": "ADM_R",
    "Declaration APPROVED by BUDGET OWNER": "BO_A",
    "Declaration REJECTED by BUDGET OWNER": "BO_R",
    "Declaration FINAL_APPROVED by SUPERVISOR": "SUP_A",
    "Declaration REJECTED by SUPERVISOR": "SUP_R",
    "Request Payment": "REQ",
    "Payment Handled": "PAY",
    "Declaration REJECTED by EMPLOYEE": "EMP_R",
}

# Plain names, used to describe where a case leaves the written process.
STEP_NAME = {
    "SUB": "employee submitted",
    "ADM_A": "administration approved",
    "ADM_R": "administration rejected",
    "BO_A": "budget owner approved",
    "BO_R": "budget owner rejected",
    "SUP_A": "supervisor gave final approval",
    "SUP_R": "supervisor rejected",
    "REQ": "payment requested",
    "PAY": "payment made",
    "EMP_R": "employee rejected",
}
STATE_NAME = {
    "start": "the start",
    "submitted": "a submission",
    "adm_ok": "administration's approval",
    "bo_ok": "the budget owner's approval",
    "rejected": "a rejection",
    "final": "final approval",
    "requested": "the payment request",
    "paid": "payment",
    "ended": "the employee's rejection",
}

# Rules 1-5 of docs/conformance_rules.md as allowed transitions.
TRANSITIONS = {
    "start": {"SUB": "submitted"},
    "submitted": {"ADM_A": "adm_ok", "ADM_R": "rejected"},
    "adm_ok": {"BO_A": "bo_ok", "BO_R": "rejected", "SUP_A": "final", "SUP_R": "rejected"},
    "bo_ok": {"SUP_A": "final", "SUP_R": "rejected"},
    "rejected": {"SUB": "submitted", "EMP_R": "ended"},
    "final": {"REQ": "requested"},
    "requested": {"PAY": "paid"},
    "paid": {},
    "ended": {},
}
ACCEPTING = {"paid", "ended"}
FINISHING_LABELS = {"Payment Handled", "Declaration REJECTED by EMPLOYEE"}

# Follow-up reading (2026-12-16), reported by analysis/followups.py and never
# used by main(): the employee's rejection is a hand-back. It may end the case,
# be followed by a resubmission, or be recorded straight after the employee's
# own submission. Everything else stays as written above.
LENIENT_TRANSITIONS = copy.deepcopy(TRANSITIONS)
LENIENT_TRANSITIONS["ended"] = {"SUB": "submitted"}
LENIENT_TRANSITIONS["submitted"]["EMP_R"] = "ended"


def first_deviation(labels, transitions=TRANSITIONS):
    """None if the sequence fits the written process, else a plain description.

    Steps the description doesn't name are skipped, because
    docs/conformance_rules.md reports them separately and doesn't call them a
    violation. The rest of the sequence still has to fit, so a case can fail on
    a named step around one of them.
    """
    state = "start"
    for label in labels:
        token = TOKENS.get(label)
        if token is None:
            continue
        nxt = transitions[state].get(token)
        if nxt is None:
            return f"after {STATE_NAME[state]}: {STEP_NAME[token]}"
        state = nxt
    if state not in ACCEPTING:
        return f"ends after {STATE_NAME[state]}"
    return None


def days(a, b):
    return (b - a).total_seconds() / 86400


def p90(values):
    """Nearest-rank 90th percentile."""
    ordered = sorted(values)
    return ordered[max(0, math.ceil(0.9 * len(ordered)) - 1)]


def summary(values):
    if not values:
        return {"cases": 0, "median_days": None, "p90_days": None}
    return {
        "cases": len(values),
        "median_days": round(statistics.median(values), 1),
        "p90_days": round(p90(values), 1),
    }


def timings(cases):
    to_final, bo_wait, to_payment = [], [], []
    for case in cases:
        ev = case["events"]
        names = [e["concept:name"] for e in ev]
        if "Declaration FINAL_APPROVED by SUPERVISOR" in names:
            fa = names.index("Declaration FINAL_APPROVED by SUPERVISOR")
            subs = [i for i in range(fa) if names[i] == "Declaration SUBMITTED by EMPLOYEE"]
            if subs:
                to_final.append(days(ev[subs[-1]]["time:timestamp"], ev[fa]["time:timestamp"]))
        for i, name in enumerate(names):
            if name == "Declaration APPROVED by ADMINISTRATION":
                for j in range(i + 1, len(names)):
                    if names[j] in ("Declaration APPROVED by BUDGET OWNER", "Declaration REJECTED by BUDGET OWNER"):
                        bo_wait.append(days(ev[i]["time:timestamp"], ev[j]["time:timestamp"]))
                        break
                    if names[j] not in ("Declaration APPROVED by ADMINISTRATION",):
                        break
        if names and names[-1] == "Payment Handled" and "Declaration SUBMITTED by EMPLOYEE" in names:
            first_sub = names.index("Declaration SUBMITTED by EMPLOYEE")
            to_payment.append(days(ev[first_sub]["time:timestamp"], ev[-1]["time:timestamp"]))
    return {
        "submission_to_final_approval": summary(to_final),
        "budget_owner_wait": {**summary(bo_wait), "over_7_days": sum(w > 7 for w in bo_wait)},
        "submission_to_payment": summary(to_payment),
    }


def score(cases):
    finished = [c for c in cases if c["events"] and c["events"][-1]["concept:name"] in FINISHING_LABELS]
    deviations = collections.Counter()
    unnamed = collections.Counter()
    follows = 0
    for case in finished:
        labels = [e["concept:name"] for e in case["events"]]
        for label in {l for l in labels if l not in TOKENS}:
            unnamed[label] += 1
        reason = first_deviation(labels)
        if reason is None:
            follows += 1
        else:
            deviations[reason] += 1
    with_rejection = sum(
        any(e["concept:name"] in ("Declaration REJECTED by ADMINISTRATION", "Declaration REJECTED by BUDGET OWNER",
                                  "Declaration REJECTED by SUPERVISOR", "Declaration REJECTED by PRE_APPROVER",
                                  "Declaration REJECTED by MISSING") for e in c["events"])
        for c in finished
    )
    skipped_admin = sum(
        not any(e["concept:name"] == "Declaration APPROVED by ADMINISTRATION" for e in c["events"])
        and any(e["concept:name"] == "Declaration FINAL_APPROVED by SUPERVISOR" for e in c["events"])
        for c in finished
    )
    return {
        "cases": len(cases),
        "finished": len(finished),
        "not_finished": len(cases) - len(finished),
        "follows_written_process": follows,
        "follows_share": round(follows / len(finished), 4) if finished else None,
        "cases_with_unnamed_step": sum(
            any(e["concept:name"] not in TOKENS for e in c["events"]) for c in finished
        ),
        "unnamed_steps": dict(unnamed.most_common()),
        "first_deviations": [{"where": k, "cases": v} for k, v in deviations.most_common()],
        "cases_with_a_rejection": with_rejection,
        "final_approval_without_administration": skipped_admin,
        "timing_days": timings(finished),
    }


def main():
    import hashlib

    md5 = hashlib.md5(LOG.read_bytes()).hexdigest()
    if md5 != EXPECTED_MD5:
        raise SystemExit(f"Log checksum {md5} doesn't match the published {EXPECTED_MD5}")
    cases = read_log(LOG)
    by_year = collections.defaultdict(list)
    for case in cases:
        by_year[case["events"][0]["time:timestamp"].year].append(case)
    results = {
        "dataset": {
            "name": "BPI Challenge 2020: Domestic Declarations",
            "citation": "van Dongen, Boudewijn (2020): BPI Challenge 2020: Domestic Declarations. Version 1. "
            "4TU.ResearchData. dataset. https://doi.org/10.4121/uuid:3f422315-ed9d-4882-891f-e180b5b4feb5",
            "licence": "CC BY-NC 4.0",
            "md5": md5,
            "sha256": sha256(LOG),
            "cases": len(cases),
            "events": sum(len(c["events"]) for c in cases),
        },
        "rules": "docs/conformance_rules.md",
        "cases_by_start_year": {str(y): len(v) for y, v in sorted(by_year.items())},
        "scored": {str(y): score(by_year[y]) for y in (2018, 2017)},
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
