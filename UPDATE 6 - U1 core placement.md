UPDATE 6: U1 core placement — VC/CB ladder, balancing staircase, and per-pin rail decoupling
(placement only, nothing routed yet)

Chip wiring:
- U1 anchored at the centre of the core field, with every bypass cap now
  sitting at the pin it belongs to. LDOIN, NEG5V, AVSS, BAT and CVDD each
  have their cap on the pin, so the loop closes at the pin instead of
  somewhere down a trace.
- The internal-LDO/reference caps (DVDD, TSREF, AVDD, REFHP) came in from
  the far corner of the board toward U1, but they are still not at their
  pins. That is the worst placement problem left on the board.
- Rail rework from UPDATE 5 is now true on the board, checked by net:
    CVDD  = the bulk cap plus the housekeeping pull-ups, the test point
            and the comms connector
    TSREF = the bypass cap and its test point only
- CVDD still has no high-frequency bypass beside its bulk cap, and NFAULT
  still has no pull-up - the test point is the only other pad on that net.

Footprints fixed:
- Nothing to fix: no footprint link on the board changed.
- Carried over from UPDATE 5 and re-verified on the board: the VC/CB sense
  resistor is back on the same hand-solder footprint as the rest of the
  ladder, the common-mode chokes resolve, the Nano-Fit connectors resolve
  to the Nano-Fit footprint, the pre-regulator transistor resolves, and
  every netlist part still resolves.

Blocks on the sheet:
- Whole board re-placed: every footprint moved, none added, none removed,
  netlist unchanged - pure placement, the schematic was not touched.
- Core field around U1 now holds the VC/CB sense resistors, the balancing
  resistors and the ladder caps: the filter and balancing staircase that
  UPDATE 5 could only list as pending.
- Pull-up row consolidated above U1 - the GPIO, ALERT and bus pull-ups
  pulled out of the scatter they were left in, now close to their pins and
  all on CVDD.
- Comms termination left at the connector end, far from U1 - correct, that
  network belongs at the comms connector, not at the transceiver pins.
  The pre-regulator's base sits just as far out for the same reason and
  has no distance requirement.

Pending:
- Routing has not started: no track segments, no vias, no copper pours.
- The connector / pre-regulator half is still at its pre-layout position on
  the far side of the board: the pre-regulator, the comms connectors, the
  Nano-Fit connectors, the chokes, the link resistors and the test points.
  Those come in next, as placed blocks.
- No board edge exists: the file has no Edge.Cuts geometry at all, which
  blocks DRC and any plot or gerber output.
- Pour the solid AVSS ground plane and thermal copper for the balancing
  resistors and the pre-regulator; add the CVDD high-frequency bypass; add
  the NFAULT pull-up; run the final DRC.
- Save the board before committing. What is on disk is an earlier save -
  the evening's placement only exists in KiCad's Local History snapshot,
  and the board file still has the editor lock on it.

Learned:
- A bypass cap on an internal LDO or reference output is not a filter, it
  IS the regulator/reference loop. Distance is series inductance, so a cap
  parked across the board is not decoupling the pin at all. TI's layout
  guidance names the REFHP cap as the one to place closest.
- Placement rules split by which end of the net the part touches: a cap
  that shunts a pin has to sit at that pin, a resistor holding a DC-static
  node can sit anywhere on the trace, and a daisy-chain termination
  belongs at the connector. There is no middle case.
- The VC/CB ladder plus balancing staircase is what fills the core area.
  The pre-regulator, comms and connector blocks have to be placed as their
  own anchored groups or they stay parked on the far side of the board.
