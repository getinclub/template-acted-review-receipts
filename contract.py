"""Validate a frozen synthetic journey, without consulting external state."""


def is_tick(value):
    return type(value) is int and value >= 0


def validate(issued, expires, handoff, receipt, attempt):
    if not is_tick(issued) or not is_tick(expires) or issued >= expires:
        raise ValueError("invalid issue/expiry ticks")
    for observed in (handoff, receipt):
        if observed is not None and not is_tick(observed):
            raise ValueError("invalid observed tick")
    attempt_tick = None
    if attempt is not None:
        if type(attempt) is not tuple or len(attempt) != 2:
            raise ValueError("attempt must be an exact tick/outcome pair")
        attempt_tick, outcome = attempt
        if not is_tick(attempt_tick) or type(outcome) is not str or outcome not in ("confirmed", "rejected"):
            raise ValueError("invalid observed attempt")
    prior = issued
    for observed in (handoff, receipt, attempt_tick):
        if observed is not None:
            if observed < prior:
                raise ValueError("observed milestones must not regress")
            prior = observed
