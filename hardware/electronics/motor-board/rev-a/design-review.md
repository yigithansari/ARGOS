# ARGOS Motor Control Board RevA — Final Design Review

Date: 2026-12-22 | Updated review: 2026-12-22 | Input: ARGOS_MotorBoard_RevA(2).zip | Tool: KiCad CLI 10.0.8

**Disposition: Conditional design freeze. Not released for fabrication.** Electrical CAD checks passed at error severity. Schematic/PCB metadata sync verified. Close placement export, archive completeness, manufacturing and system safety gates before ordering. No source design changes were made during this review.

## 1. Evidence and CAD checks

- ERC: 0 errors, 7 warnings (4 missing custom DRV8874 symbol/footprint library warnings and 3 generic connector footprint-filter warnings for J1–J3).
- DRC with zone refill and schematic parity: 0 error-severity violations, 0 unconnected pads, 5 library warnings (2 U1/U2 unavailable library; 3 modified fiducial footprints). Parity: 0 issues (previously 8 warning-severity field mismatches; all resolved in the new archive). The saved project also contains two explicit U1/U2 footprint-library-mismatch exclusions; these do not waive the need to archive and verify the custom footprints.
- Five DRC test categories are disabled by the project (courtyard missing, track endpoint not centered on via, tuning geometry, symbol footprint filter, footprint component type versus pads); the checks are therefore not exhaustive.
- Generated test BOM, position CSV (DNP excluded), 10 Gerber layers and separate PTH/NPTH drill files successfully in an isolated working copy. No manufacturer DFM or physical validation performed.
- Source archive contains embedded symbol/footprint data but project custom-library table uses absolute Windows paths. Archive original custom symbol and footprint libraries, and use project-relative links before calling the design reproducible.

## 2. Board and circuit observations

- Approximate outline: 74.55 × 41.15 mm, 1.6 mm stack, 4 copper layers. F.Cu signal/power zones, In1.Cu continuous GND reference (no signal tracks), In2.Cu +BATT distribution and 5 signal-track segments, B.Cu GND zone and 13 signal-track segments.
- 78 through vias: 12 thermal GND vias 0.45/0.20 mm (six in each exposed pad), 66 other vias 0.60/0.30 mm. Four NPTH M3 holes, rule areas prohibit tracks, vias and zone fills on all four copper layers. Three fiducials, 12 exposed test pads.
- Four motor nets predominantly 1.5 mm; OUT2 on both channels has 0.4 mm escape segments (total length about 3.32 mm left and 3.28 mm right, including portions within the pad). Verify temperature and current under load. Outer copper in saved stackup is 35 µm; inner copper is 17.5 µm. Intended 70 µm final outer copper is NOT yet reflected in the design data; obtain actual manufacturer stackup, confirm fine-pitch clearance with 2 oz, and update board settings to match. 
- Driver pin mapping: PH/EN mode (PMODE grounded), VM +BATT, GND/PGND/EP grounded; charge pump 22 nF CPH–CPL and 100 nF VCP–VM. 100 nF + 10 µF local VM bypass per device. Shared nSLEEP/MOTOR_EN has 100 kΩ pull-down; PWM and DIR each pulled down. nFAULT 10 kΩ pull-ups to 3.3 V. D1 cathode on +BATT, C9 positive on +BATT.
- Current trip nominal: 3.3 × 10/(3.3+10) = 2.481 V reference; RIPROPI 2.2 kΩ and nominal 450 µA/A gain yield 2.506 A. IMODE 62 kΩ selects cycle-by-cycle regulation with latched overcurrent response (reset via nSLEEP as prescribed by datasheet; normal current chopping also signals nFAULT). C10/C11 = 10 nF with 2.2 kΩ: nominal 22 µs RC, about 7.23 kHz corner; validate current trip dynamics, ADC sampling and nFAULT discrimination during PWM.
- Latest U1/U2 stencil polygon = 2.4892 × 3.4036 mm versus old 1.6 × 2.15 mm. Copper exposed pad 2.48 × 3.40 mm. Latest aperture is essentially the entire EP. TI PWP0016J example for 0.125 mm stencil is 2.46 × 3.55 mm; confirm thickness, solder volume and handling of vias under paste with assembly provider. Do not treat tenting as equivalent to a filled/capped via.
- No thermal or current-capacity certification by DRC; measure both-channel loaded operation, startup/stall and thermal behavior.

## 3. BOM / placement

37 real electronic parts represented in schematic; 35 to populate (29 SMD, 6 THT). C12/C13 DNP; C10/C11 populated. All 37 have MPN. TP1–TP12 excluded from BOM and still present on board. **Regression:** F8 synchronization cleared their PCB-level Exclude from Position Files flags; the new DNP-filtered position CSV contains all 12 test points. Four holes excluded from placement; three fiducials included in placement data as alignment features. The new DNP-filtered CSV contains 50 entries: 35 populated components, 3 fiducials and 12 test points. Before production, restore the TP1–TP12 position exclusion after the last F8 update, or filter TP1–TP12 from the generated assembly CSV. Preserve the fiducials if requested by the assembler; a blanket Exclude from BOM filter can remove fiducials too. Verify the final exported file, not just parity.
 
Closed parity items:
- C12/C13 and J1–J3: obsolete MNP values now blank on PCB and schematic.
- J4–J6: JST manufacturer field synchronized to PCB.
- ERC/DRC rerun with schematic parity: no remaining field discrepancies.

Recommended but non-blocking manufacturer metadata (MPNs unchanged). MPNs already exist for every real part. Manufacturer name is useful for resolving ambiguous codes and is advisable for the final procurement BOM; do not delay design freeze merely to populate optional fields. Follow the selected assembly vendor's required format.

| References | Manufacturer | Notes |
|---|---|---|
| C1,C3 | Yageo | 22 nF 50 V X7R, 0603 |
| C2,C4,C5,C7 | Samsung Electro-Mechanics | 100 nF 50 V X7R, 0603 |
| C6,C8 | Samsung Electro-Mechanics | 10 µF 25 V X7R, 1206; current MPN CL31B106KAHNNNE retained. **Before ordering: review the 50 V alternative** (same capacitance, dielectric, footprint, height, DC-bias effective capacitance, availability and price). Do not change the MPN until the alternative is verified and approved. |
| C9 | Panasonic | 330 µF 35 V FK; check ripple current |
| C10,C11 | Samsung Electro-Mechanics | 10 nF 0603; populated |
| C12,C13 | Samsung Electro-Mechanics | 1 nF DNP, existing Capacity field contains voltage; use Voltage Rating |
| D1 | Littelfuse | SMBJ15A-001 identified by distributor; verify exact datasheet and pulse/energy rating before ordering |
| R1,R2,R3,R5,R11–R14,R16 | Royal Ohm | 0603SAF family |
| R4,R6–R10 | Yageo | RC0603FR family |
| J1–J3 | Phoenix Contact | 1715721, 5.08 mm pitch |
| J4–J6 | JST | XH vertical, 2.5 mm |
| U1,U2 | Texas Instruments | DRV8874PWPR |

R4,R6–R10 means R4, R6, R7, R8, R9, R10. Verify manufacturer order codes and availability at purchasing.

## 4. Release gates

Before ordering:
1. Parity check closed (0 issues). Before ordering, restore/filter TP1–TP12 placement exclusion and verify final BOM/position consistency. Keep custom driver libraries in project archive; record intentional fiducial modifications and explicit U1/U2 exclusions.
2. Manufacturer: outer 70 µm final copper, 0.20 mm plated holes through 1.6 mm board, annular ring 0.125 mm, solder mask / stencil and under-EP via process and cost. Confirm THT assembly options, fiducial requirements, actual stack and fabrication constraints.
3. System integration: 3S battery, BMS and Power Board must safely absorb/manage regenerated energy. SMBJ15A is transient protection, not a sustained braking-energy sink; do not assume the BMS can always accept reverse current. Validate VM peak versus 25 V bypass capacitor rating and component tolerances; test emergency braking and battery disconnect. No added braking hardware was authorized in this revision.
4. **REMINDER AT PRODUCTION RELEASE — C6/C8:** Revisit a 10 µF, 50 V X7R 1206 replacement for the present 25 V CL31B106KAHNNNE. Evaluate actual DC-bias performance at 3S battery voltage, physical compatibility and price; if suitable, approve the exact replacement MPN and update the BOM/schematic/PCB fields. Changing only the MPN is acceptable only if the replacement is genuinely footprint-compatible and electrically suitable. No component change has been made in this review.
5. Generate final files from frozen synced project, inspect all Gerber layers and drill locations in viewer, confirm BOM/position with assembler and retain release package.
6. Bench validation without battery first: current-limited supply, unpowered short check, verify 3.3 V and nSLEEP defaults, verify VREF, single motor low duty, current/FAULT response, two motors with load, controlled stall/transient test and thermal measurements. Use appropriate energy absorption for motor tests (a supply may not sink reverse current).

## Sources

- TI DRV8874 datasheet: https://www.ti.com/lit/ds/symlink/drv8874.pdf (current sensing/regulation, mode table, stencil and package drawings)
- Phoenix Contact 1715721: https://www.phoenixcontact.com/en-gb/products/printed-circuit-board-terminal-mkds-15-2-508-1715721
- Panasonic C9: https://industrial.panasonic.com/sa/products/pt/aluminum-cap-smd/models/EEEFK1V331P
- Yageo C1/C3: https://yageogroup.com/download/specsheet/CC0603KRX7R9BB223
- C6/C8 Samsung specification: https://static6.arrow.com/aropdfconversion/c7595c5570933f2bdfdf2f86415345d8757fcc69/specsheetcl31b106kahnnn20251128.pdf
- D1 exact MPN distributor: https://www.ozdisan.com/p/tvs-diyotlar-386/littelfuse-smbj15a-001-685687
