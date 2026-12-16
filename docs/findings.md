# Findings: the written process vs the log

Data: BPI Challenge 2020, Domestic Declarations (van Dongen, 2020, 4TU.ResearchData, CC BY-NC 4.0). 10,500 travel-expense declarations, 56,437 recorded events, Eindhoven University of Technology, 2017–2019.

The written process is in [written_process.md](written_process.md). The rules for comparing it with the log were written down before scoring, in [conformance_rules.md](conformance_rules.md). Every number below comes from `results/results.json` (main result), `results/followups.json` (follow-up counts, run afterwards to explain the main result) or `analysis/followups.py`.

## Main result (2018, the year the description covers)

**8,151 of 8,260 declarations finished in the data. 7,303 of those (89.6%) followed the written process exactly**, as defined in the rules file.

The other 848 left it at these points:

| Where the case left the written process | Declarations |
|---|---:|
| The employee rejected their own declaration, then submitted it again | 837 |
| Payment was made without a payment request first | 7 |
| The employee rejected it straight after submitting | 4 |

Almost all of that gap is one step, and it depends on how the rejection rule is read (finding 1).

## Finding 1: the rejection rule doesn't describe what people do

The description presents two alternatives after a rejection: the employee resubmits, or the employee also rejects the request. It doesn't say what follows the employee's rejection. I read it as ending the case and wrote that into the rules before scoring. That reading gives 89.6%.

The log shows the employee's rejection going two ways. There are 1,204 of them in 2018. 956 are followed by a resubmission. The other 248 end the declaration.

- **The 956 resubmissions** come a median of 5.2 hours after the employee's rejection. The tail is long: 356 come more than a day later, 132 more than a week later, and the longest is 150 days.
- **The 248 endings** never resubmit. The employee's rejection comes a median of 22.4 hours after the approver's rejection, and 216 of these declarations had been submitted only once. They are spread across the year, 16 in January and 29 in December, against a log that runs to June 2019, so it isn't a cut-off.

Resubmissions have other causes too. Of the 979 resubmissions in 2018, 956 follow an employee's rejection, 19 follow administration's, 2 the supervisor's, 1 the budget owner's, and 1 a step the description doesn't name. So the description's stated path, "the employee resubmits" directly after an approver's rejection, happens, just rarely.

If the employee's rejection is read as a hand-back, so that it may end the case, be followed by a resubmission, or be recorded straight after the employee's own submission, **8,143 of the 8,151 (99.9%) follow the written process.** Eight fail under either reading:

- **Seven payments with no recorded request:** declarations 115669, 124535, 138147, 136996, 138710, 142992, 141310. Six were paid 37 to 56 days after final approval; 115669 was paid 284 days after. Payment here is stamped by a nightly batch: 6,804 of 7,903 payments are at 17:31 and none is on a weekend. The log can't show whether the request step was skipped or just not recorded.
- **Declaration 108210**, which records two submissions in a row after several rejection cycles. It also contains the one 2018 step the description doesn't name. It fails on the repeated submission.

Both readings are reported because the source states neither. The strict one is the pre-registered result. The lenient one is a follow-up in `results/followups.json`. If the 109 unfinished declarations are counted as non-conforming, the shares fall to 88.4% and 98.6% of all 8,260.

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

Only 9 of 2,176 finished 2017 declarations (0.4%) followed the written process. 2,021 cases went from a submission straight to the supervisor's final approval, skipping administration. 663 contain a pre-approver approval the description never names. The two groups overlap. This matches the organisers' note that the 2017 pilot "changed slightly on several occasions". The description only fits 2018, which is why the two years are never pooled.

## Checks on the data

- No case has a timestamp earlier than the event before it.
- 10 pairs of consecutive events share a timestamp. They keep the order recorded in the file.
- One example declaration from each departure group was read event by event to confirm the label fits.

## What these results don't show

- The description is the organisers' summary, not the university's own SOP.
- Resources are anonymised. The log can't show whether a skipped budget-owner step was because one person held both roles, so both paths count as following the process.
- The 248 declarations that end on the employee's rejection are counted as finished because the log has no later event. They may be abandoned claims, or claims finished outside the system. The log can't tell.
- "Not finished" in 2018 is 109 declarations. 100 were saved as drafts and never submitted. 9 ended on a rejection with no next step recorded.
