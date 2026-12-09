"""Read an XES event log with the standard library only.

Events keep their order in the file, which is the recorded order within each
case. Timestamps are parsed to timezone-aware datetimes.
"""
import gzip
import hashlib
from datetime import datetime
from xml.etree.ElementTree import iterparse


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def _value(element):
    kind = _local(element.tag)
    raw = element.get("value")
    if kind == "date":
        return datetime.fromisoformat(raw)
    if kind == "float":
        return float(raw)
    if kind == "int":
        return int(raw)
    if kind == "boolean":
        return raw == "true"
    return raw


def _attributes(element):
    return {child.get("key"): _value(child) for child in element if child.get("key") is not None}


def read_log(path):
    """Return a list of cases: {"attributes": {...}, "events": [{...}, ...]}."""
    cases = []
    with gzip.open(path, "rb") as handle:
        for _, element in iterparse(handle, events=("end",)):
            if _local(element.tag) != "trace":
                continue
            events = [_attributes(child) for child in element if _local(child.tag) == "event"]
            attributes = {
                child.get("key"): _value(child)
                for child in element
                if _local(child.tag) != "event" and child.get("key") is not None
            }
            cases.append({"attributes": attributes, "events": events})
            element.clear()
    return cases


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()
