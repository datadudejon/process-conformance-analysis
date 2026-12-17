# Process conformance analysis

This repository compares a written procedure with the event log from the system that ran it. The case is the travel-expense process at Eindhoven University of Technology, from the BPI Challenge 2020 Domestic Declarations log: 10,500 declarations and 56,437 events from 2017 to 2019.

The rules for the comparison were written down before the log was opened ([conformance_rules.md](docs/conformance_rules.md)), and the main result is in [results/results.json](results/results.json). Follow-up counts that explain it are in [results/followups.json](results/followups.json).

## Findings

- **The rejection rule leaves out a step.** The written process says that after a rejection the employee either resubmits or rejects the declaration, which ends it. In 2018 the log has 1,204 employee rejections. 956 are followed by a resubmission, and 248 end the case. Treated as the end, 7,303 of 8,151 finished declarations follow the process (89.6%). Allowed before a resubmission, 8,143 do (99.9%).
- **No approval step has a deadline.** Submission to payment has a median of 8.0 days and a 90th percentile of 20.3. 123 of 2,874 budget-owner waits pass 7 days (4.3%), and the log shows no sign of a 7-day reroute to supervisors.
- **Eight declarations fail under either reading.** Seven have a payment with no recorded request. Declaration 108210 records two submissions in a row.

2017 was a pilot with a different process, and only 9 of its 2,176 finished declarations follow the written one. The years are reported separately.

## Run it

Download `DomesticDeclarations.xes.gz` from [4TU.ResearchData](https://doi.org/10.4121/uuid:3f422315-ed9d-4882-891f-e180b5b4feb5) and put it in `data/raw/`. The log isn't stored in this repo. The scorer checks its MD5 hash before scoring (`6a78c39491498363ce4788e0e8ca75ef`), so a different file stops the run.

```
python -I analysis/conformance.py
python -I analysis/followups.py
python -I analysis/test_conformance.py
```

Only the Python standard library is needed.

## Layout

- `analysis/conformance.py`: the rules as state transitions, and the scorer.
- `analysis/followups.py`: counts that explain the main result, including the second reading of the rejection rule.
- `analysis/test_conformance.py`: tests for the rules.
- `analysis/xes.py`: reads the XES log.
- `docs/written_process.md`: the process, written out before the log was opened.
- `docs/conformance_rules.md`: how the log is checked against it.
- `docs/findings.md`: the findings, with limits and caveats.
- `results/`: JSON written by the scripts.

## Data

BPI Challenge 2020: Domestic Declarations, Boudewijn van Dongen, 2020, 4TU.ResearchData, CC BY-NC 4.0. The raw log is not redistributed here.
