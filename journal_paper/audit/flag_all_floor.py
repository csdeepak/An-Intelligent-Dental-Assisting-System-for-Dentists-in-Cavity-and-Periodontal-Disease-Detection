"""9 Dec 2026. The flag-all floor of Section VI-B: a constant naming all 32 FDI codes in every image has
recall 1 and, by Eq. (2), F1 = 2P/(32N + P) = 2p/(1 + p) with p = P/(32N). Inputs are the scored
DENTEX counts of Section VIII (164 images, 477 carious teeth). Run from the repo root."""
N, P = 164, 477
p = P / (32 * N)
f1 = 2 * P / (32 * N + P)
assert abs(f1 - 2 * p / (1 + p)) < 1e-12
print(f"N={N} P={P} p={p:.4f} ({p:.3f}) flag-all F1={f1:.4f} ({f1:.3f}); eight-molar constant 0.320")
