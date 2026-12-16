# How the log is checked against the written process

Written after listing the log's activity names and counts, and before computing any conformance result. The only things looked at were: case and event counts, the 17 activity names and how many cases contain each, the resource and role values, and the time range.

## Mapping the log to the written steps

| Written step | Log activity |
|---|---|
| 1. Employee submits | `Declaration SUBMITTED by EMPLOYEE` |
| 2. Travel administration decides | `Declaration APPROVED by ADMINISTRATION`, `Declaration REJECTED by ADMINISTRATION` |
| 3. Budget owner decides | `Declaration APPROVED by BUDGET OWNER`, `Declaration REJECTED by BUDGET OWNER` |
| 4. Supervisor decides | `Declaration FINAL_APPROVED by SUPERVISOR`, `Declaration REJECTED by SUPERVISOR` |
| 5. Director decides | No activity in the log |
| 6. Payment requested | `Request Payment` |
| 7. Payment made | `Payment Handled` |
| Employee also rejects | `Declaration REJECTED by EMPLOYEE` |

**Not named in the written process:** `APPROVED by PRE_APPROVER`, `REJECTED by PRE_APPROVER`, `SAVED by EMPLOYEE`, `REJECTED by MISSING`, and the three `FOR_APPROVAL` activities. A case containing one of these is reported as "includes a step the description doesn't name". It isn't called a violation: the description is a short summary, so the step may well be legitimate.

## What counts as following the written process

Events are read in the order they're recorded within each case. Events with the same timestamp keep that order.

A case follows the written process when its events, read as a sequence, fit this pattern:

1. It starts with a submission.
2. Each submission is followed by travel administration's decision.
3. If administration approves: optionally the budget owner's decision, then the supervisor's decision.
   - The budget owner step is optional because the description says only one of the two steps happens when the budget owner and supervisor are the same person. Resources are anonymised, so the log can't show whether they were the same person. Both paths count as following the process.
4. After any rejection (by administration, budget owner or supervisor), the next event is either a new submission, which starts again at rule 2, or the employee's own rejection, which ends the case.
5. After the supervisor's final approval: `Request Payment`, then `Payment Handled`, and nothing after.

Anything else is a path the description doesn't cover. Each such case is labelled with the first point where it leaves the pattern, for example "submitted, then supervisor decided without administration".

**Steps the log can't check:** the director step (no activity for it), and whether a missing budget-owner step was because the roles were held by one person.

## Which cases are counted

- **Year:** the year of the case's first event. The organisers describe the 2018 process; 2017 was a pilot that changed during the year. Results are reported for 2018 and 2017 separately, never pooled. Cases starting in any other year are counted and reported, not scored.
- **Finished cases:** ones whose last event is `Payment Handled` or the employee's rejection. Other cases are reported as "not finished in the data" and left out of the conformance share, because the log may have been cut off before they ended.

## Timing

All durations are calendar time: weekends and holidays count. They're measured between recorded events, which isn't necessarily when the work happened.

- **Submission to final approval:** from the last submission before the supervisor's final approval, to that approval.
- **Budget owner waiting time:** from administration's approval to the budget owner's decision, in cases that have both. The written process has no deadline here. The organisers' research question mentions 7 days, so the result reports how many waits exceed 7 days. That number tests the question; it isn't a rule the process states.
- **Submission to payment:** from the first submission to `Payment Handled`.

Medians and 90th percentiles are reported, with the number of cases behind each.

## Note added 2026-12-10, after scoring

Rule 4 treats the employee's rejection as the end of a case. That is my reading of "the employee also rejects the request"; the source doesn't define what follows. The main result uses the rule as written above. A follow-up, run afterwards and reported separately, shows the result if "employee rejects, then resubmits" is allowed.

## Note added 2026-12-16, after review

The checker now does what the paragraph above says about steps the description doesn't name. It skips them and judges the rest of the sequence, instead of stopping and recording the unnamed step as the departure. The main 2018 result is unchanged: 7,303 of 8,151 (89.6%). It changes the reason recorded for some 2017 cases, where an unnamed step used to stop the check before the missing administration step was reached.

The lenient reading of rule 4 is in `analysis/conformance.py` as `LENIENT_TRANSITIONS`. It is used only by `analysis/followups.py`, which writes `results/followups.json`. The rule text above is unchanged.
