"""Compare two offline invitation observations against frozen expectations."""
from journey import assess

A = (0, 120, 5, 35, (60,"confirmed"))
B = (0, 120, 5, 155, None)
EXPECTED_A = ("accepted","on_time","confirmed")
EXPECTED_B = ("accepted","late","unverified")

if __name__ == "__main__":
    for label, args, expected in (("Control A",A,EXPECTED_A),("Delayed B",B,EXPECTED_B)):
        got = assess(*args)
        print(f"{label}: {got} | expected {expected} | {'MATCH' if got == expected else 'MISMATCH'}")
