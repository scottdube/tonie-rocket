# Traps

Surprises and corrections, written the turn they were learned.

## CAM: a "valid" toolpath can still skip holes (2026-12-10)

The plasma 2D Profile ops held **hand-picked contours** from before the flame holes and the
Ø12 wire hole were cut. Regenerating reported both ops valid with no warnings, yet the flame
M4 holes and the Ø12 had no toolpath. Only a top-view screenshot with the flame hidden showed it.
Fix: select by **face + loop type** (inner loops / outer loop) so new holes join on regenerate.
Check after any hole change: screenshot each op isolated, flame hidden, and count the loops
(`cam_select_geometry` reports `curve_paths`: 25 inner, 1 outer as of Fusion v12).
