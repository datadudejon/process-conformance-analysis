# Findings: the written process vs the log

Data: BPI Challenge 2020, Domestic Declarations (van Dongen, 2020, 4TU.ResearchData, CC BY-NC 4.0). 10,500 travel-expense declarations, 56,437 recorded events, Eindhoven University of Technology, 2017–2019.

The written process is in [written_process.md](written_process.md). The rules for comparing it with the log were written down before scoring, in [conformance_rules.md](conformance_rules.md). Every number below comes from `results/results.json` (main result) or `analysis/followups.py` (follow-up counts, run afterwards to explain the main result).

## Main result (2018, the year the description covers)

**8,151 of 8,260 declarations finished in the data. 7,303 of those (89.6%) followed the written process exactly**, as defined in the rules file.

The other 848 left it at these points:

| Where the case left the written process | Declarations |
|---|---:|
| The employee rejected their own declaration, then submitted it again | 837 |
| Payment was made without a payment request first | 7 |
| The employee rejected it straight after submitting | 4 |

One gap explains almost all of it, and it depends on how the rejection rule is read (finding 1).

## Finding 1: the rejection rule doesn't describe what people do

The description presents two alternatives after a rejection: the employee resubmits, or the employee also rejects the request. It doesn't say what happens after the employee's rejection. I read it as ending the case, and wrote that into the rules before scoring.

The log records both, one after the other: the employee rejects, then resubmits.

- In 2018 there were 979 resubmissions. 956 of them (97.7%) came straight after the employee's own rejection.
- The employee's rejection is always recorded by a staff member in the employee role, never by SYSTEM. It comes a median of 23 hours after the approver's rejection, and none within a minute, so it isn't an automatic status change.
- The resubmission then follows a median of 5.2 hours after the employee's rejection.
- If "employee rejects, then resubmits" is allowed, **8,137 of the 8,151 finished declarations (99.8%) follow the written process.**

So the two readings give 89.6% and 99.8%. Either way, the written rule leaves out a step that happens in nearly every resubmission. A reader can't tell from the text that the employee's rejection usually comes before a resubmission. Only the log shows it.

## Finding 2: there's no deadline, and some approvals wait

The written process gives no deadline for any approval.

- **Budget owner, where one decided:** 2,874 waits in 2018, from administration's approval to the budget owner's decision. Median 0.9 days, 90th percentile 4.9 days. 123 (4.3%) took longer than 7 days, the figure in the organisers' research question.
- **Where no budget owner appears:** 5,225 waits from administration's approval straight to the supervisor's decision. Median 0.9 days. 198 (3.8%) took longer than 7 days. If late budget-owner approvals were rerouted to supervisors after 7 days, these waits would cluster just past day 7. They don't: they thin out steadily from day 0 onwards. So the log shows no sign of a 7-day reroute.
- **Submission to final approval:** 7,903 declarations. Median 1.9 days, 90th percentile 7.8 days.
- **Submission to payment:** 7,903 declarations. Median 8.0 days, 90th percentile 20.3 days.

All are calendar days between recorded events.

## Finding 3: what the log answers that the description doesn't

These counts use all 8,260 declarations from 2018.

- **Who requests and makes payment:** the description doesn't say. In the log, every payment request and payment was recorded by SYSTEM (7,896 requests, 7,903 payments).
- **How many times a declaration can be resubmitted:** the description sets no limit. 737 declarations were submitted twice, 98 three times, and 13 four to seven times.
- **When the director approves:** the description says "in some cases". The log has no director activity at all, so this can't be checked.

## The 2017 pilot was a different process

Only 9 of 2,176 finished 2017 declarations (0.4%) followed the written process.

- 1,437 went from submission straight to the supervisor's final approval, with no administration step.
- 663 had an approval from a pre-approver, a role the description never names.

This matches the organisers' note that the 2017 pilot "changed slightly on several occasions". The description only fits 2018, which is why the two years are never pooled.

## Checks on the data

- No case has a timestamp earlier than the event before it.
- 10 pairs of consecutive events share a timestamp. They keep the order recorded in the file.
- One example declaration from each departure group was read event by event to confirm the label fits.

## What these results don't show

- The description is the organisers' summary, not the university's own SOP.
- Resources are anonymised. The log can't show whether a skipped budget-owner step was because one person held both roles, so both paths count as following the process.
- "Finished" includes declarations whose last event is the employee's rejection (248 in 2018). Finding 1 shows that step is usually followed by a resubmission, so a few of these may be unfinished, not abandoned.
- "Not finished" in 2018 is 109 declarations. 100 were saved as drafts and never submitted. 9 ended on a rejection with no next step recorded.
