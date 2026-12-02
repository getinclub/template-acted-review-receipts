# The Invitation With No Confirmation

A synthetic invitation dashboard marks two journeys complete. The controlled receipt and attempt record support one completion, but not the other. Fix the offline classifier so it doesn't conflate evidence from different checkpoints.

Edit only `assess` in `journey.py`. Preserve the validator, monitor and unit tests. Run on Python 3.11+ with the standard library only.

```sh
python monitor.py
python -m unittest discover -v
```

The monitor is informational; unittest is the local acceptance gate. A PR against main should include before/after output and explain which observations support a terminal status.

## Exact API

`assess(issued, expires, handoff, receipt, attempt) -> tuple[str, str, str]`

- `issued` and `expires` are exact nonnegative built-in integer ticks with `issued < expires`. Expiry is exclusive.
- `handoff` and `receipt` are each an exact nonnegative built-in int or `None` (unobserved). A handoff is an observed provider acceptance marker. A receipt is an observed controlled recipient receipt, not just a handoff.
- `attempt` is `None` or an exact two-tuple `(tick, outcome)`. The tick is an exact nonnegative built-in int and outcome is an exact str, either `"confirmed"` or `"rejected"`, as observed.
- Among present milestones, the order issued → handoff → receipt → attempt must be nondecreasing, even across missing milestones. Equal times are allowed. An observed milestone at/after expiry is valid timeline data, not invalid input. Validate all input first, even unneeded or expired values. No coercion, booleans, or subclasses. Invalid values raise `ValueError`; message and precedence are unspecified.

Return an exact tuple `(handoff_status, receipt_status, completion_status)`:

- Handoff: `"accepted"` if observed, else `"unverified"`.
- Receipt: `"unverified"` if absent, `"on_time"` if before expiry, otherwise `"late"`.
- Completion: first matching rule wins:
  1. Missing attempt **or** receipt: `"unverified"`.
  2. Both observed, receipt at/after expiry: `"late_receipt"`.
  3. Timely receipt, attempt at/after expiry: `"expired_attempt"`.
  4. Both timely: return the exact observed attempt outcome.
- A timely receipt and attempt count even if handoff telemetry is missing. Absence is not proof of failure or nonoccurrence. None and zero are distinct.

This classifies only the supplied, synthetic evidence. It does not send invitations or handle identities, credentials, authentication, account actions, real email, wall-clock time, retries, or external systems.
