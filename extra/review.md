# KoiReader board review (schematic and layout)

Date: 2026-12-04. Files reviewed: `boards/koireader/koireader.kicad_sch` and `koireader.kicad_pcb` as committed in `a9e193f`.

> The board has changed since this review: it is 48 mm wide (not 46), the holes
> are M2 and 2.5 mm from every edge, and the USB-C moved 1 mm out with its nets
> re-routed. Dimensions below are the old ones. Open items are in
> [TODO.md](../TODO.md).

## Verdict

**I found no design error that would stop the board from working.** The power path, charger, regulator, power latch, RP2040 core, flash, USB, display booster and frontlight are all wired correctly. Every pin I checked matches its datasheet. Before you order, deal with these items:

1. **Battery pad positions.** The removed case document had them wrong; use the board's positions (see B1).
2. **Two firmware settings the hardware depends on:** a longer crystal start-up delay (S3) and the CHRG pull-up (S5).
3. **Decide on the loading fees** for the 8 extended parts (see "Before ordering").
4. **Regenerate the fab files** (`build/fab/`) from the current board.

## Checks run

| Check | Result |
|---|---|
| ERC (kicad-cli, all severities) | 0 errors, 0 warnings |
| DRC with schematic parity | 0 errors, 0 unconnected pads, 0 footprint/parity errors. 2 warnings: J1 silkscreen crosses the board edge, which is cosmetic (the fab clips it) |
| Fab-profile rules in `koireader.kicad_dru` | Present, including the "Side button pegs" rule (it was dropped once before; it is still there) |
| BOM against the fab's stock (snapshot 2026-12-03) | All 33 lines in stock, all allow economic assembly. Lowest stock is the FNR4030S inductor (32 k) and USBLC6 (13 k) |
| Display pin-out against the GDEY029T94-FL03 datasheet and CAD drawing | Matches (see S7) |
| FH34SRJ footprint against the Hirose drawing | Pin 1, lead row and nail positions match |

## Schematic, block by block

### Power path: OK
- **USB → D7 (B5819W) → VSYS**, and **battery → Q1 (AO3401A) → VSYS**. Q1 is wired correctly as an ideal diode (G = VBUS, S = VSYS, D = BATT):
  - On battery, VBUS is pulled to 0 by R9 + R10 (15 kΩ), so Q1 is on.
  - On USB, Vgs ≈ +0.3 V, so Q1 is off and its body diode is reverse-biased.
  - The system load stays off the charger's BAT pin, so the TP4054 sees a clean C/10 end of charge.
- **TP4054:** R8 = 10 kΩ gives 100 mA, as intended (0.18C for the 560 mAh cell).
- **ME6211:** VIN = VSYS, CE = PWR_EN, 4.7 µF in and 10 µF out. Dropout is about 120 mV at 100 mA.

### Power latch: OK
- Any of the four side buttons (through D1–D4), USB (through D5) or GPIO15 (through D6) raises PWR_EN. R11 100 kΩ + C21 100 nF hold it for roughly 20 ms after release.
- Worst-case CE levels: about 2.6 V from USB or GPIO, about 2.3 V from a button on a 3.0 V cell. Both are well above the ME6211's high threshold.
- The GPIO15 pull-down at reset is harmless: the button keeps the regulator on until the firmware sets GPIO15 high.
- **Behaviour to know:** while USB is plugged in, the board cannot switch itself off, because D5 keeps it on. The firmware should show a "charging" screen rather than try to power down.

### Buttons: OK, with margin to watch
Each button connects VSYS to a 10 k / 22 k divider, so the GPIO sees 0.69 × VSYS:

| VSYS | GPIO level | Note |
|---|---|---|
| 5.0 V (USB at 5.25 V) | 3.44 V | Under the 3.8 V absolute maximum |
| 4.2 V (full battery) | 2.9 V | |
| 3.3 V | 2.27 V | |
| 3.0 V | 2.06 V | Just above VIH (2.0 V) |

The firmware should shut down at about 3.3–3.4 V anyway (see S4), so this margin is enough.

### Battery measurement: OK
- Q2/Q3 switch the 100 k / 100 k divider on only while 3V3 is up, so there is no drain when the board is off. Q3 orientation is correct.
- BAT_SENSE = VBAT / 2 (2.1 V maximum) into ADC0, with 100 nF on the node.

### RP2040 core: OK
- 1V1: VREG_VOUT goes to both DVDD pins, with 1 µF + 2 × 100 nF next to the pins.
- VREG_VIN, USB_VDD and ADC_AVDD go to 3V3. TESTEN is grounded. There are 5 GND vias in the exposed pad.
- Flash: W25Q128JVSIQ with QSPI wired straight across. R2 (CS pull-up) is DNP, as in Raspberry Pi's minimal design.
- BOOTSEL: SW6 through R1 1 kΩ on QSPI_SS. RUN: SW5 plus a test pad.
- SWD: SWCLK, SWDIO, RUN and GND test pads.
- EPD SPI uses SPI0 pins: SCK on GPIO6 and TX on GPIO3.

### USB: OK
- CC1 and CC2 each have their own 5.1 kΩ pull-down, so C-to-C chargers will supply 5 V.
- D+/D− have 27 Ω series resistors and USBLC6-2SC6 protection, routed through the part (pins 1/6 and 3/4 are the same line inside).
- VBUS capacitance is 4.8 µF, under USB's 10 µF limit.

### Display: OK
- **Pins:** the J4 pin-out matches the datasheet's 24-pin table.
  - BS1 is grounded, which selects 4-wire SPI.
  - VPP, the TS pins and the NC pins are left open, as the datasheet says.
  - VCI and VDDIO go to 3V3.
- **Booster:** Q4 AO3400A meets the reference requirements (Vgs(th) ≤ 1.5 V, ≥ 30 V, low Rds(on)).
  - R26 2.2 Ω is the RESE sense resistor; R25 1 MΩ is the gate pull-down.
  - The B5819W diodes (40 V, about 0.35 V at low current) meet the "≥ 30 V, ≤ 430 mV" requirement. D8 and D9 are oriented correctly for the negative charge pump.
- **Capacitors:**
  - The 0603 caps on VGH, VGL, VSH and VCOM are 50 V. The datasheet asks for ≥ 25 V.
  - The flying cap C32 is 4.7 µF / 25 V X5R. Under about 20 V of bias it keeps only about 1 µF, but that is enough for the pump.

### Frontlight: OK
- J5 pins 1–2 are the anode, pins 5–6 the cathode, and pins 3–4 are left open. This matches the "FL Pin define" table in the panel drawing.
- R23 47 Ω runs from VSYS. Q5 is the low-side switch, with R24 100 kΩ keeping it off during boot.
- Worst case on USB is about 41 mA at 100 % duty: under the LED limit of 60 mA, and about 80 mW in R23 against its 125 mW rating.

## Layout

- **Placement against the case dimensions.** These all match the case dimensions agreed earlier:
  - side buttons at x 20.0 / 44.0 / 68.75, unlock at 21.0
  - USB-C centre at x 44.2
  - reset and boot at (82.2, 33.75) and (76.55, 33.75)
  - holes 3 mm from every edge, each with a Ø5 copper keepout
  - nothing on the screen side, and no parts inside the 42 × 30 battery bay
- **Grounding.** GND is poured on both layers and stitched with 98 vias.
- **Booster loop** (L1, Q4, R26, D10, C31). It is compact, within about 8 mm, and close to J4.
- **Crystal.** Its traces to XIN/XOUT are about 6 mm, with the load caps next to it. That is acceptable.
- **Decoupling.** Every RP2040 supply pin has a capacitor within about 2 mm. C10 and C12 are next to VREG_VOUT and DVDD.
- **USB route.** D+/D− run about 50 mm each with 2 vias, from U3 down to R3/R4 under U1 and back up. That is fine at full speed (12 Mbit/s), but it is the longest detour on the board. If you ever re-route this area, putting R3/R4 between U3 and U1 would halve the length.
- **Track widths.** Power nets (VSYS, +BATT, PREVGH/GL, RESE, frontlight) use 0.35 mm; signals use 0.2 mm. These are adequate for the currents involved.
- **Display cable fit.** Checked against the panel drawing:
  - The 24-pin FPC is 14.4 mm from the panel edge to its tip. Folded around the right-hand notch (x 86.2), its tip lands at about x 75.5–76.5, inside J4's contacts. J4 opens towards the notch, and pin 1 is at the top (USB edge), which matches FPC pin 1 after the fold.
  - The frontlight FPC is 30 mm. Folded the same way, its tip reaches about x 60–61, while J5's contacts are at about x 62. **The light cable may have 1–3 mm of slack** and bow slightly. Check this with a paper mockup or the real panel. It is not a reason to move J5.

## Issues and suggestions

### Fix before ordering

**B1. Battery pad positions (the case document has since been removed).**
- The board has + (J2) at (3.0, 18.0) and − (J3) at (3.0, 21.5).
- The old case document said + at (3.0, 25.0) and − at (3.0, 28.5).

Use the board's positions for the case, and make sure they match the side the battery's wires leave from. This only affects the case and the wiring, not the board.

**B2. The fab output is older than the board.**
`build/fab/` was generated at 01:24; the board was last saved at 01:25 (a hidden text flag). The change does not alter copper, but regenerate the files before uploading so they match exactly.

### Firmware notes (the hardware needs them)

**S3. Crystal start-up.**
- Y1 (YXC X322512MSB4SI) is specified with CL = 20 pF and ESR up to 80 Ω. Raspberry Pi's recommended crystal is 10 pF and 50 Ω.
- With 27 pF caps the effective load is about 16.5 pF. It will oscillate a few ppm fast, which is irrelevant for USB.
- Start-up margin is lower than on a Pico. Set `PICO_XOSC_STARTUP_DELAY_MULTIPLIER=64` in the build; this is the usual fix for boards with non-Abracon crystals.
- If a board still fails to start its clock, try R5 = 0 Ω, then caps of about 33 pF.
- **Other projects** (checked 2026-12-04):
  - 16nx faderbank (github.com/16n-faderbank/16nx): the same circuit as this board (C9002, 27 pF + 27 pF, 1 kΩ on XOUT). It is assembled at the fab, and the author has built boards from it.
  - rp2040-devboard (Cosmin-Mare): 33 pF. RP2040_Board (Ahmed0Sherif): 20 pF. Neither says whether the board was built.
  - In the Raspberry Pi forum thread about this crystal, a Raspberry Pi engineer gives 50 Ω as the maximum ESR; this part is rated 80 Ω.
  - Several RP2040 boards, including QMK keyboards, fixed boot problems with `PICO_XOSC_STARTUP_DELAY_MULTIPLIER=64`.
  - Conclusion: no change needed, but set the multiplier in firmware.

**S4. Battery readings flatten near empty.**
- The ADC reference is the 3V3 rail. Below about 3.4 V on the battery, the regulator drops out and 3V3 falls with the cell.
- The ADC ratio then stops tracking VBAT. Readings in that range read high and barely change.
- Shut down at about 3.4–3.5 V, measured while 3V3 is still regulated, and don't rely on readings below that.

**S5. CHRG pull-up on GPIO23.**
- TP4054 CHRG is open-drain, so the GPIO needs its internal pull-up.
- Turn the pull-up on only while VBUS_SENSE (GPIO24) is high. With USB unplugged, the pull-up can leak a few tens of µA backwards through the unpowered TP4054.

**S6. GPIO plan.**
| Function | GPIO |
|---|---|
| Buttons A / B / C / unlock | 12 / 13 / 14 / 25 |
| PWR_HOLD | 15 (set high first thing in `main`) |
| Frontlight PWM | 22 (PWM slice 3A) |
| CHRG | 23 |
| VBUS sense | 24 |
| Battery ADC | 26 (ADC0) |
| EPD | SCK 6, MOSI 3, CS 7, DC 8, RST 9, BUSY 10 |

### Optional improvements (not needed to work)

- **Debug test pads.** Add pads for UART0 (GPIO0/1) and 3V3. They help with bring-up and current measurements and cost nothing at the fab.
- **Battery polarity.** Nothing protects against swapped battery wires: the TP4054's BAT pin would take the reverse current until the cell's protection trips. The + and − silkscreen is there. Solder carefully, or use a red/black-wired cell.
- **Off-state drain.** It is estimated at a few µA to about 20 µA. The main contributors are D7's Schottky reverse leakage at higher temperatures, the TP4054's BAT drain and the ME6211 in shutdown. That still means more than a year on the shelf. Measure it on the first board: connect a meter in series with the battery and leave the board off.
- **USB-C centring.** The connector sits 0.2 mm off centre (already in TODO.md). Cosmetic, and the case can absorb it.

## Before ordering (from earlier decisions)

- **Loading fees.** 8 parts are in the fab's extended class and carry a per-part loading fee:
  - RP2040
  - TYPE-C-31-M-12
  - FH34SRJ-24S
  - FH34SRJ-6S
  - SKRTLAE010 (×4)
  - ME6211C33M5G-N
  - USBLC6-2SC6
  - FNR4030S470MT

  The rest are basic or preferred. The crystal, B5819W and 47 Ω resistor turned out to be basic, so no fee. Possible swaps:
  - The ME6211 could become a basic-class 3.3 V LDO with an enable pin.
  - The USBLC6 could be dropped or replaced with a basic ESD part.
  - The RP2040, connectors, side switches and inductor have no practical basic-class alternative.
- **Frontlight resistor.** Bench-test the frontlight to settle R23 (47 Ω or 39 Ω); this is in TODO.md.
