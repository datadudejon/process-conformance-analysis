"""First look: what the log contains. No conformance results here."""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from xes import read_log  # noqa: E402

LOG = Path(__file__).parent.parent / "data" / "raw" / "DomesticDeclarations.xes.gz"

cases = read_log(LOG)
events = [e for c in cases for e in c["events"]]
print("cases", len(cases), "events", len(events))
print("trace attribute keys", sorted({k for c in cases for k in c["attributes"]}))
print("event attribute keys", sorted({k for e in events for k in e}))

labels = collections.Counter(e.get("concept:name") for e in events)
print("\nactivity labels (events, cases containing it):")
in_cases = collections.Counter(l for c in cases for l in {e.get("concept:name") for e in c["events"]})
for label, n in labels.most_common():
    print(f"  {n:6d} {in_cases[label]:6d}  {label}")

print("\nresources", collections.Counter(e.get("org:resource") for e in events).most_common())
print("roles", collections.Counter(e.get("org:role") for e in events).most_common())
stamps = [e["time:timestamp"] for e in events if "time:timestamp" in e]
print("time range", min(stamps), max(stamps))
