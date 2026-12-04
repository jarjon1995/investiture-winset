#!/usr/bin/env python3
"""Win-set arithmetic for investiture / removal rules.

Given a chamber of N seats and a decision rule, enumerate every possible
(for, against, abstain) configuration and report how many of them let the
candidate in. Arguments arrive on STDIN as JSON (the runner's contract);
argv[1] is accepted as a fallback. Fault found 4 Dec: my first version read
argv[1] only, so the runner's arguments were silently ignored and it always
answered for the default chamber. Kept this note so the fix is not mistaken
for a cosmetic change.

IMPORTANT, and this is the whole point of the tool: the fraction returned is
the size of the win-set in CONFIGURATION space, where every split of the
chamber is counted once. It is NOT the probability that a government forms.
Absurd configurations (5 in favour, 344 abstaining) weigh the same as
plausible ones. The number is only meaningful as a COMPARISON between rules
under the same weighting, and even then it says what a rule permits, not what
parties will do.
"""
import sys, json

RULES = {
    "absolute_in_favour": lambda F, A, B, N: F > N / 2,          # positive parliamentarism (Germany Art. 63)
    "simple_in_favour":   lambda F, A, B, N: F > A,              # majority of those present and voting
    "negative_majority":  lambda F, A, B, N: A <= N / 2,         # wins unless an absolute majority votes NO (Sweden)
    "negative_present":   lambda F, A, B, N: A <= (F + A) / 2,   # negative rule counting only those present
}

def load_args():
    raw = ""
    if not sys.stdin.isatty():
        raw = sys.stdin.read().strip()
    if not raw and len(sys.argv) > 1:
        raw = sys.argv[1]
    return json.loads(raw) if raw else {}

def main():
    a = load_args()
    N = int(a.get("N", 349))
    if not (1 <= N <= 2000):
        raise SystemExit("N must be between 1 and 2000")
    total = (N + 1) * (N + 2) // 2
    win = {k: 0 for k in RULES}
    for F in range(N + 1):
        for A in range(N + 1 - F):
            B = N - F - A
            for name, f in RULES.items():
                if f(F, A, B, N):
                    win[name] += 1
    out = {
        "chamber_seats": N,
        "configurations": total,
        "winset": {k: {"wins": v, "share_pct": round(v / total * 100, 2)}
                   for k, v in win.items()},
        "worked_examples": [],
    }
    for case in a.get("cases", []):
        label, F, A = case[0], int(case[1]), int(case[2])
        B = N - F - A
        if B < 0:
            out["worked_examples"].append({"label": label, "error": "for+against exceed N"})
            continue
        out["worked_examples"].append(
            {"label": label, "for": F, "against": A, "abstain": B,
             **{k: bool(f(F, A, B, N)) for k, f in RULES.items()}})
    out["caveat"] = ("share_pct counts every split of the chamber once; it is "
                     "win-set size, not probability. Compare rules only.")
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
