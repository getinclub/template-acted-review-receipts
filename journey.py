"""Report synthetic invitation journey evidence without taking any action."""
from contract import validate


def assess(issued, expires, handoff, receipt, attempt):
    validate(issued, expires, handoff, receipt, attempt)
    handed_off = "accepted" if handoff is not None else "unverified"
    received = "unverified" if receipt is None else ("on_time" if receipt < expires else "late")
    if handed_off == "accepted":
        completion = "confirmed"
    else:
        completion = "unverified"
    return handed_off, received, completion
