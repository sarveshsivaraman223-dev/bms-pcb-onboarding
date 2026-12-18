# BMS PCB Onboarding

KiCad 9 project for the Formula Slug battery management system (BMS) onboarding board. The board monitors 16 cells with a TI BQ79616-Q1 (U1), with a pre-regulator (Q1), isolated daisy-chain communications, and Nano-Fit and Molex harness connectors.

## Status (2026-10-19)

- **DRC, error level:** clean. `kicad-cli pcb drc --severity-error` on the saved board reports 0 errors and 0 unconnected items, exit code 0.
- **DRC, warning level:** not addressed. Dangling vias and one dangling track, silkscreen text size and thickness, and silkscreen overlap and clipping remain.
- **ERC:** `kicad-cli sch erc` on the current schematic reports 0 errors and 72 warnings, exit code 0. The 72 warnings are listed under [Open items](#open-items).
- **Routing:** the board is partly routed. The isolated comms far side is partly routed, and UPDATE 7 lists 24 nets still to route. Other nets are still open. See [Open items](#open-items).

## Contents

| Path | What it is |
| --- | --- |
| `BMS PCB ONBOARDING.kicad_sch` | Main schematic. It has no hierarchical sheets. |
| `BMS PCB ONBOARDING.kicad_pcb` | Main board: 137 footprints, 777 track segments, 128 vias, and one AVSS copper zone on In1.Cu. |
| `BMS PCB ONBOARDING.kicad_pro` | Project file: net classes and rule settings. |
| `BMS PCB ONBOARDING.kicad_dru` | Custom design rules file. It is 0 bytes, so it is empty. |
| `BMS PCB ONBOARDING.kicad_prl` | Local KiCad state. Git ignores it. |
| `BalanceSenseBlock.kicad_sch` | Standalone schematic for the balance and sense block. The main schematic does not reference it. |
| `TBB PCB ONBOARDING.kicad_sch` | Separate schematic for the TBB board. Its main part is an STM32G474RETx MCU. |
| `project_footprints.pretty/` | Project-local footprint library (`.kicad_mod` files). |
| `fp-lib-table`, `sym-lib-table`, `design-block-lib-table` | Library tables. The symbol table points to `../fs-components/formula_slug_symbol_library.kicad_sym`, which is not in this folder tree on this machine. |
| `erc-report-2026-10-12.rpt` | Older ERC report from 2026-10-12, with 16 errors and 132 warnings. It is superseded by the current run. |
| `UPDATE 6 - U1 core placement.md` | Design log: U1 placement, the VC/CB ladder, and rail decoupling. |
| `UPDATE 7 - routing audit 2026-10-16.md` | Design log: routing audit, widths, planes, connectors, and open items. |
| `tools/kicadsexp.py` | S-expression parser shared by the audit scripts. |
| `tools/width_audit.py` | Trace-width inventory by net group, with zone and via summaries. |
| `_restore_backup_2026-10-10T12-17-26-861/`, `_restore_backup_2026-10-16T00-21-06-949/` | Snapshots of the project files from earlier restores. Kept for reference. |
| `.gitignore` | Ignores lock files, backups, `.history/`, and `*.kicad_prl`. |

## Main circuit

- **U1, BQ79616PAPRQ1:** cell monitor. VC taps run from VC0 to VC16 and feed the sense and balancing network.
- **Balancing:** CB balance nets, with sense resistors and ladder caps on the VC taps.
- **Pre-regulator, Q1 (ZXTN25100DGTA):** the pass device for the pre-regulated rails.
- **Rails and references:** CVDD, LDOIN, NEG5V, NPNB, AVDD, DVDD, TSREF and REFHP, each with bypass caps.
- **Isolated comms:** COMHP/COMHN and COMLN/COMLP pass through option links, isolation capacitors (C701, C702, 2.2 nF 1206), common-mode chokes (FL701, FL702), and TVS diodes (D701, D702, PESD1CAN) to the daisy-chain connectors.
- **Host and status:** I2C_SCL, I2C_SDA, ALERT, DQ, NFAULT and GPIO5 to GPIO8.
- **Connectors:**
  - J3 and J5: 512810598, 0.5 mm pitch, 7-pin footprint.
  - J4 and J6: Molex Nano-Fit 1x2 SMD 90 deg. J4 and J6 are pin-mirrored and wired in parallel on DQ and Net-(J4-Pin_1).
  - J701 and J702: 430450200.
- **Test points:** TP501 to TP509 are in the schematic. They are not on the board. See [Open items](#open-items).

## Board layout

- Four copper layers are declared:
  - F.Cu: 610 segments, used for the ladder and digital routing.
  - In1.Cu: the AVSS ground zone (`GND_Plane`). Its outline covers a band of the board, not the full area.
  - In2.Cu: named `Power_Signal`. It has no zone and no tracks, so it is unused.
  - B.Cu: 167 segments, used for sense returns and isolated comms.
- Net classes are defined in the project file but not assigned to any net, so their widths and clearances are not enforced. Each track width is hand-picked.
- Connector pads 1 to 5 on J3 and J5 have a 0.15 mm clearance override, in the board and in the library footprint. The default clearance is 0.18 mm, and the 0.5 mm pitch pads only leave a 0.15 mm gap.
- The 0805 resistor courtyards were repaired to one closed rectangle, in the board and in `RES_CRCW_0805_VIS-L.kicad_mod`.

## Checks

Run these from the project folder. The KiCad CLI is at `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`.

```bash
KCLI=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli

# Error-level DRC on the saved board
"$KCLI" pcb drc --format json --severity-error \
  -o /tmp/drc.json "BMS PCB ONBOARDING.kicad_pcb"

# ERC on the schematic
"$KCLI" sch erc --output /tmp/erc.rpt "BMS PCB ONBOARDING.kicad_sch"

# Trace-width and zone audit (reads .history/ by default; pass the board path to override)
python3 tools/width_audit.py "BMS PCB ONBOARDING.kicad_pcb"
```

Close the board in KiCad or reload it from disk before saving. A KiCad editor lock can overwrite fixes made on disk.

## Open items

Routing and planes:

1. Flood U1's exposed pad into the In1 AVSS plane with a thermal via array. The device reaches ground only through traces and vias today.
2. Pour In2.Cu as AVSS and stitch it to In1, or bring the B.Cu sense returns back to F.Cu. The B.Cu runs have no reference plane.
3. Widen or re-place the In1 pour. It stops short of the digital and test-point block.
4. Finish routing the isolated comms far side at 0.25 mm and keep the pairs uniform.
5. Route DQ. The pair has to swap sides once between J5 and J4, so plan a jog or a via pair to B.Cu.

Nets and connections:

6. Add a pull-up on NFAULT. The open-drain output cannot signal without one.
7. Add a high-frequency bypass cap beside the CVDD bulk cap.
8. Connect V- (J3 pin 1) to AVSS. It has no copper today.
9. Decide the intent of Net-(J4-Pin_1). It touches only three connector pins, with no IC or passive. If it is the datalink companion, 0.25 mm is right. If pack current passes through the Nano-Fits, it needs a much wider power path.
10. Confirm the unassigned connector pads. UPDATE 7 marks J5 pads 2 to 4 as deliberate no-connects. The mechanical pads are also unassigned.

Schematic:

11. Decide TP501 to TP509. They are in the schematic but not on the board, so the next "Update PCB from Schematic" brings them back. Keep them or remove them in the schematic.
12. Resolve the 72 ERC warnings:
    - 12 CRCW08050000Z0EAHP, 4 CRCW060351R0JNEA, 4 RC0603JR-070RL, 4 CL10B221JB8NNNC, 4 C0603C105K8RACAUTO, 4 1206J2K00222KXR, 2 GCM155R71A104KA55D and 2 ERJ-3EKF1001V symbols, plus 9 "5012" test-point symbols and 2 PESD1CAN symbols, are not in the symbol libraries that the project's symbol table points to. `sym-lib-table` only lists `formula_slug_symbol_library`, which lives in `../fs-components/` and is not present here.
    - 2 `Conn_01x02_Pin` symbols don't match the copy in the `Connector` library.
    - 7 pin-to-pin warnings: unspecified and passive pins are connected, mostly on Q1.
    - Some nets have multiple names, for example BAT/VC16, COMHP/COMMH_P, COMHN/COMMH_N and AVSS/GND.
13. The ERC run earlier this session also reported NEG5V on U1 pin 44 as an excluded power input with no driver. The current run does not show it. Confirm the schematic state is intended.
14. Fix the GPIO5 to GPIO8 pull-down order. The resistor row does not match the pin order, so one run crosses the others.

Rules:

15. Make the net classes apply to their nets, or delete the ones that do not.
16. Populate `BMS PCB ONBOARDING.kicad_dru`. It is 0 bytes now. Earlier audits found 144 bytes, and the cause of the change is unknown.
17. Fix the warning-level DRC items: dangling vias and one dangling track, silkscreen text size and thickness, and silkscreen overlap and clipping.

## Git

The repository is at the project root. Commit `70d4d6f` ("UPDATE 8: Finished routing and placement") contains the board file and the two footprints repaired for DRC. Schematics, the project file, the rules file and most footprints are not tracked yet. The commit message says routing is finished, but the open items above show it is not.
