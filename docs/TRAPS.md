# Traps

Surprises and corrections, written the turn they were learned.

## CAM: a "valid" toolpath can still skip holes (2026-12-10)

The plasma 2D Profile ops held **hand-picked contours** from before the flame holes and the
Ø12 wire hole were cut. Regenerating reported both ops valid with no warnings, yet the flame
M4 holes and the Ø12 had no toolpath. Only a top-view screenshot with the flame hidden showed it.
Fix: select by **face + loop type** (inner loops / outer loop) so new holes join on regenerate.
Check after any hole change: screenshot each op isolated, flame hidden, and count the loops
(`cam_select_geometry` reports `curve_paths`: 25 inner, 1 outer as of Fusion v12).

## Edge flange direction follows the edge you pick (2026-12-10)

Making the TopBracket legs (fusion-essentials `sheet_create_flange`, outer height 14): flanges on
the base's **wall-side** edges (z 14) went **away from the plate** (bbox z to 26.1), with
`start_edge` and with `tangent_to_side` alike. Picking the **plate-side** edges (z 12.1) with
`tangent_to_side` put the legs where wanted (bbox z 0–14). Read the bbox after every flange;
`created: true` says nothing about which way it went.

## A component can't be moved to another sheet-metal rule from the MCP (2026-12-11)
Deck and Shelf share rule "Steel (mm)" (Deck was made as a copy of Shelf). fusion-essentials can
copy and edit rules but has no way to change a component's active rule (the API property
Component.activeSheetMetalRule is writable, but script exec is off), and the flange definition
is unreadable to it. So a gauge change on one of them changes both. Fix = in the Fusion browser,
right-click the component's sheet-metal rule entry > Change Rule (or the API property).
The rule "Steel 14ga deck" (1.9 mm) was created for the deck, unattached until that's done.

## A flat pattern built inside a since-removed occurrence goes stale for good (2026-12-11)

The Shelf flat pattern was made while Shelf:1 existed; Shelf:1 was later removed
(timeline "RemoveInstance-Shelf:1"). From then on every Shelf:N showed a warning on its
Flat Pattern, the API read `has_flat_pattern: null`, and DXF export said "no readable flat
pattern". **Update Flat Pattern does not fix it.** Fix: right-click the Flat Pattern in the
browser → Delete (the MCP can't: a flat pattern isn't a timeline feature, and a background
Delete key is ignored), then `sheet_create_flat_pattern` on the floor's underside face.
The rebuilt flat matched the hand-made ezdxf DXF to 0.01 mm. The Deck's blue flat-pattern
icon is its normal icon, not a warning (its menu offers no Update).
