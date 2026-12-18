UPDATE 7: routing, trace widths, planes and terminations (2026-10-16)

Status: routing in progress. Board saved 16:47:23 - 137 footprints, 789 track
segments, 127 vias, 1 copper zone, 0 test points on the board.
All numbers below are parsed from the board files (see "Method" at the end).
Nothing here is a DRC or ERC result - no KiCad CLI is available in this
environment.


Widths actually on the board
----------------------------

    0.2 mm    482.2 mm of copper
    0.25 mm   980.8 mm of copper
    0.5 mm    260.7 mm of copper
    total    1723.7 mm   (F.Cu and B.Cu only; no inner-layer tracks)

Per group, with the width I would use:

    Cell balance CB0-CB16       17 nets  0.25 (main) + 0.2 escapes   -> 0.25
    Sense Net-(U1-VC0..16)      17 nets  0.2 (main) + 0.25           -> 0.2
    Tap junctions VC0-VC15      16 nets  0.2, F.Cu only              -> 0.2
    Ground AVSS                 1 net    0.5 escapes + In1 plane     -> 0.5 + plane
    Top of stack BAT            2 nets   0.5                        -> 0.5
    Comms COMHN/P, COMLN/P      4 nets   0.25                       -> 0.25
    Pre-reg + rails             6 nets   0.5 pass path, 0.25 rest    -> same
    Reference rails             4 nets   0.25                       -> 0.25
    Host/status + GPIO5-8       7 nets   0.25                       -> 0.25

Sizing basis: IPC-2221 external layer, 1 oz copper, 10 C rise.
0.2 A -> 0.033 mm, 0.1 A -> 0.013 mm, 1 mA -> 0.00002 mm.
So every width above is set by manufacturability and pad entry, not by current,
except the 0.5 mm power path.

If a net is ever used as a real power path, the numbers change completely:
1 A -> 0.30 mm, 2 A -> 0.78 mm, 5 A -> 2.77 mm, 10 A -> 7.19 mm (10 C rise).


Planes
------

  In1.Cu   one AVSS zone, clearance 0.508 mm, min thickness 0.25 mm, filled.
           Outline box x 65.00-83.00, y 36.00-83.75.
           U1's exposed pad (6.5 x 6.5 mm, centre 67.28/78.05) is 0% covered
           by the fill - sampled on a 0.25 mm grid, 0 of 676 points inside.
           The pad reaches ground only through traces and 6 AVSS vias that sit
           inside the pour.
  In2.Cu   completely empty. This is true in all 628 revisions of Local
           History - In2.Cu has never carried a single copper object.
           Consequence: the B.Cu routing (625.0 mm over 40 nets, including
           248.6 mm of sense nets and 140.6 mm of comms) has no reference plane
           under it.
  F.Cu     the ladder, tap junctions, ground escapes, digital.
  B.Cu     sense returns and comms.

Pour history today: 4 AVSS/In1 pours existed 15:09-15:35 (all filled, 0.508 mm
clearance), dropped to 2 at 15:35:10, then none; a single zone was re-poured
from ~16:18. The 0.508 mm clearance on a buried plane is conservative - it pulls
copper off every via and trace; 0.25-0.3 mm is the normal value.


Rule areas (the green hatching)
-------------------------------

60 rule areas (keepouts) exist, all on F.Cu, all hosted inside footprints
(C602, R603, C209, C704, R705/706/707/708/709/710/711/714/715/716, ...), each
built as "tracks not_allowed, vias not_allowed, pads allowed", hatch 0.508.
They are footprint-local, not isolation keepouts.

Checked all 60 against all 789 segments: none contains F.Cu copper, so all are
satisfied. Four have B.Cu copper passing under them (C704 AVSS, R707 COMHN,
R708 COMHN, R711 COMHP 0.25 mm), which the F.Cu-only rule areas do not restrict.


Terminations and open ends
--------------------------

GPIO5-GPIO8 (U1 pins 57, 56, 55, 54) each go to a 10k 0805 to AVSS: R3, R4,
R2, R1. That is a pull-down, and it matches TI's treatment for unused GPIO pins
(10k to AVSS). Note UPDATE 6 says the GPIO pull-ups are on CVDD - the board says
AVSS. The CVDD row holds the I2C/ALERT pull-ups.
Route order note: the resistor row reads R4, R2, R3, R1 left to right = GPIO6,
GPIO7, GPIO5, GPIO8, which is not the pin order 5/6/7/8, so GPIO5's run crosses
GPIO6 and GPIO7 (GPIO8 does not cross anything).

NFAULT: no pull-up anywhere. Its only pads are U1.62 and TP508. As drawn the
open-drain fault output cannot signal.

V- : one pad (J3.1), no copper, and AVSS never reaches it. Still the missing
pack-negative connection.

Unassigned pads (no net at all): J3.6, J3.7, J5.6, J5.7 (0.6 x 2.6 mm end pads
on the 7-pin connectors), plus the mechanical pads H1-H4, J4.MP x2, J6.MP x2,
J701/J702 body pads.

Nets with pads but no copper: 28 of 102 at 16:28, down to 2 of 102 in the
16:47:23 save. Only NFAULT and V- are still without copper.

The isolated comms far side was routed during the afternoon: 28 nets (the
COMMH/COML_OPT links, ISO_COMMH/P_N, ISO_COMML/P, the four series-cap far pads
Net-(C70x-Pad2), the four TVS nodes Net-(D70x-Padx) and the eight choke nodes
Net-(FL70x-Nx+-)) now carry 322.5 mm of copper in 145 segments, every segment at
0.25 mm on F.Cu and B.Cu - which is the width the whole channel wants.


Connectors
----------

J4 and J6 are Molex Nano-Fit 1x2 SMD 90 deg (1.24 x 2.49 mm pads, 8.2 mm MP).
J6.1 = DQ, J6.2 = Net-(J4-Pin_1); J4.1 = Net-(J4-Pin_1), J4.2 = DQ, so the two
connectors are pin-mirrored and wired in parallel. J5 (same footprint as J3)
uses pad 1 = Net-(J4-Pin_1) and pad 5 = DQ, pads 2/3/4 are deliberate
no-connects.

  DQ              pads U1.58, J6.1, J5.5, J4.2     no copper   -> 0.25 mm
  Net-(J4-Pin_1)  pads J6.2, J5.1, J4.1            no copper   -> 0.25 mm ?
  V-              pad J3.1 only                    no copper   -> 0.5 mm

Net-(J4-Pin_1) touches nothing but the three connector pins - no IC pin, no
passive. If it is the companion wire of the datalink, 0.25 mm is right. If the
pack current is meant to pass through the Nano-Fits, that pair is a power path
and the widths above are orders of magnitude short. Not resolvable from the
files: confirm intent.

Routing note: DQ is the left-hand pin at J6 (x 95.07) and J5 (x 107.27) but the
right-hand pin at J4 (x 120.47), so the pair must swap once between J5 and J4 -
plan a jog or a via pair to B.Cu.


Test points
-----------

Nine test points existed (TP501-TP509, through-hole 2.4 mm pads on *.Cu, in a
3 x 3 grid at x 95.3/100.0/104.7, y 80.2/85.0/89.7):

    DVDD  LDOIN  REFHP
    TSREF AVDD   NFAULT
    CVDD  NEG5V  NPNB

They were deleted from the board between 16:36:36 and 16:36:47, but they are
still in the schematic (last saved 00:21), so the next "Update PCB from
Schematic" will bring them back. Electrically they are inert (open stubs, no
load); practically they are the only access to the chip's internally generated
rails. If they are meant to go, remove them in the schematic too.


Net classes
-----------

All five classes still enforce nothing: netclass_assignments is null and
netclass_patterns is empty, so every width on the board is hand-picked.
The custom rules file BMS PCB ONBOARDING.kicad_dru was 144 bytes at 00:21 and is
now 0 bytes (16:46:57) - observed, not investigated.
The class definitions themselves are unchanged: Default 0.25/0.18,
Balance_CB 0.5/0.2, Cell_Tap_HV 0.5/0.5 (via 0.8/0.4), Iso_Comms 0.25/0.3,
Power_LDO 0.5/0.25. No via on the board uses the 0.8/0.4 size - all 127 are the
Default 0.6/0.3.


Open items
----------

1. Flood U1's exposed pad into the In1 AVSS plane with a thermal via array.
2. Pour In2.Cu as AVSS and stitch it to In1, or bring the B.Cu sense returns
   back to F.Cu - the back layer currently has no reference.
3. Widen or re-place the In1 pour: it covers a band, not the board, and stops
   at x 83 while the digital/test-point block sits at x 95-105.
4. Add the NFAULT pull-up.
5. Connect V- to AVSS.
6. Route the 24-net isolated comms far side at 0.25 mm; keep the pair uniform.
7. Decide the test points (schematic or board, not board only).
8. Resolve Net-(J4-Pin_1) intent and the four unassigned connector pads.
9. Make the net classes apply, or delete the ones that do not.


Method and limitations
----------------------

Everything was parsed from the KiCad files with s-expression scripts committed
alongside this note in tools/. The board on disk lagged the editor all day, so
most of the day's measurements come from the autosaves in .history (which is a
git repository - 628 revisions were usable for history questions).

Not available: DRC, ERC, zone refill, or any KiCad geometry engine. Clearances,
zone extents, fill coverage and rule-area overlaps are my own geometry tests, not
KiCad rule results. Trace lengths quoted for unrouted nets are straight-line
pad-centre distances. Width sizing assumes IPC-2221 external-layer, 1 oz copper
at a 10 C rise, k = 0.048.
