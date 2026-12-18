"""Distribution check: assert the generated personas' state/gender mix matches the
requested distribution (within a tolerance). Statistical, stdlib only."""
import math

def chi_square_ok(observed: dict, expected: dict, total: int, tolerance: float = 0.1):
    """Expected values as proportions (sum to 1). Two honest checks: no category's
    observed share may drift more than `tolerance` from expected, and a crude
    chi-square sum must stay under the 0.05 critical value for df = k-1.
    (A proper p-value approximation is deliberately not implemented.)"""
    if total == 0:
        return False, "no records"
    chi = 0.0
    worst = None
    for key, prop in expected.items():
        obs = observed.get(key, 0)
        exp = max(prop * total, 1e-9)
        chi += (obs - exp) ** 2 / exp
        share = obs / total
        drift = abs(share - prop)
        if worst is None or drift > worst[1]:
            worst = (key, drift)
    if worst and worst[1] > tolerance:
        return False, f"{worst[0]} share drifted {worst[1]:.2f} from expected (tolerance {tolerance})"
    # df = categories - 1; 0.05 critical values for small df
    df = max(len(expected) - 1, 1)
    crit = {1: 3.84, 2: 5.99, 3: 7.81, 4: 9.49, 5: 11.07, 6: 12.59, 7: 14.07, 8: 15.51, 9: 16.92, 10: 18.31}
    if chi > crit.get(df, 18.31 + (df - 10) * 2):
        return False, f"chi-square {chi:.1f} exceeds 0.05 critical value (df={df})"
    return True, f"chi-square {chi:.1f} within tolerance (df={df})"
