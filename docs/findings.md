# Findings: the written process vs the log

Data: BPI Challenge 2020, Domestic Declarations (van Dongen, 2020, 4TU.ResearchData, CC BY-NC 4.0). 10,500 travel-expense declarations, 56,437 recorded events, Eindhoven University of Technology, 2017–2019.

The written process is in [written_process.md](written_process.md). The rules for comparing it with the log were written down before scoring, in [conformance_rules.md](conformance_rules.md). Every number below comes from `results/results.json` (main result) or `analysis/followups.py` (follow-up counts, run afterwards to explain the main result).

## Main result (2018, the year the description covers)

**8,151 of 8,260 declarations finished in the data. 7,303 of those (89.6%) followed the written process exactly.**

The other 848 left it at these points:

| Where the case left the written process | Declarations |
|---|---:|
| The employee rejected their own declaration, then submitted it again | 837 |
| Payment was made without a payment request first | 7 |
| The employee rejected it straight after submitting | 4 |

So one gap explains almost all of it.

## Finding 1: the rejection rule is written wrong

The description says that after a rejection, the employee *either* resubmits *or* rejects the declaration too. The log shows the employee doing both, in that order: they reject it first, then resubmit.

- In 2018 there were 979 resubmissions. 956 of them (97.7%) came straight after the employee's own rejection (follow-up count).
- So "employee rejects" isn't an alternative ending. In practice it's a step before resubmitting, like acknowledging the rejection.

A reader following the written process would get this step wrong. An SOP checker reading the text alone can't catch it; only the log shows it.

## Finding 2: there's no deadline, and some approvals wait

The written process gives no deadline for any approval.

- **Budget owner:** 2,874 waits measured in 2018. Median 0.9 days, 90th percentile 4.9 days. **123 waits (4.3%) were longer than 7 days**, the figure in the organisers' research question.
- **Submission to final approval:** 7,903 declarations. Median 1.9 days, 90th percentile 7.8 days.
- **Submission to payment:** 7,903 declarations. Median 8.0 days, 90th percentile 20.3 days.

All are calendar days between recorded events. The log can't show whether a late approval was rerouted, so this result doesn't claim it was.

## Finding 3: what the log answers that the description doesn't

- **Who requests and makes payment:** the description doesn't say. In the log, every payment request and payment in 2018 was recorded by SYSTEM (7,896 requests, 7,903 payments). They're automatic steps.
- **How many times a declaration can be resubmitted:** the description sets no limit. In 2018, 737 declarations were submitted twice, 98 three times, and 13 four to seven times.
- **When the director approves:** the description says "in some cases". The log has no director activity at all, so this can't be checked.

## The 2017 pilot was a different process

Only 9 of 2,176 finished 2017 declarations (0.4%) followed the written process.

- 1,437 went from submission straight to the supervisor's final approval, with no administration step.
- 723 included a pre-approver, a role the description never names.

This matches the organisers' note that the 2017 pilot "changed slightly on several occasions". It shows the description is only valid for 2018, which is why the two years are never pooled.

## What these results don't show

- The description is the organisers' summary, not the university's own SOP.
- Resources are anonymised. The log can't show whether a skipped budget-owner step was because the same person held both roles, so both paths count as following the process.
- "Not finished" in 2018 is 109 declarations. 100 of them were saved as drafts and never submitted. 9 ended on a rejection with no next step recorded.
