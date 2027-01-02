# KoiReader

A minimal pocket e-book reader: a custom RP2040 board, a 2.9″ e-ink display
with a frontlight, and a 3D-printed case. It is the final version of an
[earlier prototype](https://github.com/akarp0508/badger-ereader) built on the
Pimoroni Badger 2040, very similar to it, with some improvements. Open source
hardware, designed with heavy AI assistance.

![The assembled reader](docs/reader-front.png)

**Status:** the board is designed and the case is modelled. Neither has been
made or printed yet, and there is no firmware. The pictures are renders of the
models.

## What it is and how to use it

A reader that fits in a very small pocket, holds several books and does one
thing. It has no Wi-Fi or Bluetooth: books go over the USB cable.

The behaviour below is the plan the firmware will follow.

| Control | Where (seen from the screen) | What it does |
|---|---|---|
| A, B, C | top edge, left to right | set in firmware, for example next page, previous page and menu |
| Unlock | bottom edge, right | guards against presses in a pocket; how exactly is not decided |
| USB-C | right short edge | charges the battery and loads books |
| RESET, BOOT | back, marked R and B | for installing firmware |

- **Reading:** landscape. The e-ink holds the page while the reader is off, so
  it only uses power while turning a page, and it remembers where you were.
- **Books:** convert EPUB, PDF or text files on a PC and copy them over USB.
- **Text:** full UTF-8, left to right, with basic line breaks for Chinese and
  Japanese.
- **Light:** a few brightness levels. The reader turns off after 2 minutes
  without a button press.
- **Interface:** icons rather than words.

## Electronics

A 4-layer, 1.0 mm board of 88 × 48 mm in `boards/koireader/` (KiCad).

| Parts side | Screen side |
|---|---|
| ![Parts side](docs/board-top.png) | ![Screen side](docs/board-bottom.png) |

| Area | Part |
|---|---|
| Microcontroller | RP2040, with a 12 MHz crystal |
| Storage | 16 MB QSPI flash (W25Q128) for firmware and books; no SD card |
| Display | Good Display GDEY029T94-FL03, 2.9″, 296 × 128, over SPI, on Hirose FH34SRJ connectors |
| Battery | LiPo of about 600 mAh with protection, wires soldered to two pads (draft cell: Akyga 560 mAh, about 40 × 30 × 5 mm) |
| Charger | TP4054, about 100 mA from USB |
| Power | 3.3 V linear regulator (ME6211); USB or any side button turns it on and the microcontroller holds it on |
| Buttons | Alps SKRTLAE010 side switches for A, B, C and unlock |
| USB | USB-C with USBLC6-2SC6 protection |

The fab assembles every part, so everything on the board has to be in its
stock; only the battery wires are soldered by hand. The design review in
[extra/review.md](extra/review.md) goes through each block.

### Frontlight

The panel's four LEDs take at most 60 mA at 2.8–3.3 V. R23, a 33 Ω resistor from
the battery rail, sets the maximum, and PWM dims below it. The maximum is about
21 mA at 3.5 V, 42 mA at 4.2 V and 58 mA on USB (4.7 V), just under the panel's
60 mA rating.

These are estimates, not measurements: the panel specification gives no
brightness figure. The brightness column scales with current from an earlier
estimate.

| Level | Average current | Screen brightness |
|---|---|---|
| Very low, about 3% | under 1 mA | 3–6 cd/m² |
| Low, about 10% | 3 mA | 11–24 cd/m² |
| Medium, about 35% | 10.5 mA | 36–64 cd/m² |
| High, 100% | 30 mA | 93–193 cd/m² |

Currents are for a battery at 3.8 V. Low should be enough to read in total
darkness.

### Battery life

Rough estimates, not measurements: nothing has been built yet.

**Assumptions**
- 560 mAh cell, of which about 475 mAh is usable before the 3.4–3.5 V shutdown
- With the light off, the firmware cuts the power as soon as the page is drawn
- 35 mA while awake for a page turn (microcontroller, flash and display
  together; only the display's 3 mA comes from a datasheet)
- A full refresh keeps the reader awake for 3.5 s and a fast one for 2 s,
  including start-up (the display takes 3 s and 1.5 s of that)
- Pages turn with fast refreshes, and a full one clears the ghosting every 20th
  page. The 20 is a guess to be tuned on the real screen; the display maker
  advises every 5th

**Light off**

| Per page turn, on average | Page turns per charge | Reading, a page every 30 s |
|---|---|---|
| 0.020 mAh | about 23,500 | about 195 hours |

A full refresh every 5th page would give about 21,000 turns.

**Light on**

The reader has to stay awake to drive the light, assumed to cost 20 mA on top
of the LEDs.

| Level | Total current | Reading time |
|---|---|---|
| Very low | 21 mA | about 22 hours |
| Low | 23 mA | about 20 hours |
| Medium | 30.5 mA | about 15 hours |
| High | 50 mA | about 9 hours |

At the lower levels the microcontroller uses far more than the light, so
slowing its clock while it waits is the biggest saving available.

**Switched off:** a few µA to about 20 µA, about as much as the battery loses
by itself.

**How long a charge lasts**

| Pages a day | Light off | Light on low |
|---|---|---|
| 25 | about 10 months | about 12 weeks |
| 100 | about 5 months | about 3 weeks |
| 250 | about 11 weeks | about 10 days |

These add 1 mAh a day for the switched-off drain and the battery's
self-discharge together. "Light on low" assumes 30 s of reading per page.

## Case

A one-piece front shell and a flat backplate, about 91.9 × 51.9 × 10.6 mm, held
together by four M2 × 6 socket head screws that cut their own thread in posts on
the backplate, so there are no nuts or inserts. The sides are all one part, so no
seam runs round them. The models are in `mech/` (SolidCraft).

![Screws, front shell, display, board, button caps, battery and backplate](docs/reader-exploded.png)

- **Front shell:** the display window and all four side walls, with the openings
  for USB-C and the buttons. The board goes in from behind.
- **Backplate:** closes the back. It carries the screw posts and a stiffening
  rim, and leaves room for the battery behind the board.
- **Buttons:** four separate caps for A, B, C and unlock, each sliding in a
  guide on a thickened part of the wall. A, B and C stand slightly proud; unlock
  is flush so it is harder to press by accident.
- **RESET and BOOT:** flexible tongues cut into the backplate, so there are no
  extra parts.
- **Printing:** 0.2 mm layers. Print the front shell and the backplate with their
  outer faces down and the button caps lying flat on their bottom face. No
  supports should be needed: the openings in the walls and the screw
  counterbores print as bridges. Small ridges inside the long button guide give
  the slicer a place for the seam.

| File | What it is |
|---|---|
| `koireader_case.sc` | front shell, backplate and button caps, driven by named parameters |
| `koireader_assembly.sc` | case, board, screen, battery and screws together |
| `hardware/` | the board (exported from KiCad), screen, battery and screw models |

## Building one

> **Not ready to build yet.** Nothing here has been made or tested: not the
> board, not the case, and there is no firmware. What follows is the plan.
>
> Before ordering:
> - some parts carry a per-part loading fee at the fab: accept it or swap them
> - check that the side-button rule is still in `koireader.kicad_dru`
> - bench-test the frontlight to settle R23 (33 Ω now)
> - confirm the battery's size, charging temperature range and wire side
> - look over the routing around the USB-C

### Parts

| Part | Quantity | Notes |
|---|---|---|
| Assembled board | 1 | 4 layers, 1.0 mm, 88 × 48 mm; the fab places every component |
| Good Display GDEY029T94-FL03 | 1 | the version with the frontlight |
| LiPo cell with protection and bare wires | 1 | about 600 mAh and no bigger than 40 × 30 × 5 mm |
| M2 × 6 socket head cap screws, black | 4 | standard machine screws, 1.5 mm hex |
| Printed case | 1 | front shell, backplate and four button caps |
| Adhesive for the display and battery | | thin double-sided tape or glue |
| USB-C cable | 1 | one that carries data |

You also need a soldering iron for the two battery wires, a 1.5 mm hex key, and
a 3D printer with black filament or a print service.

### Steps

1. **Order the board.** Run `tools/build.sh` (or `tools/export_fab.sh` for the fab files alone), then upload the gerbers, BOM
   and placement file from `build/fab/` to a fab with assembly. Check the
   placement preview, above all the USB-C, which overhangs the edge.
2. **Print the case**, as described under [Case](#case). `build/stl/` has the STLs: the front shell, the backplate and the four button caps.
3. **Solder the battery** to the `+` and `−` pads. Check the polarity first:
   nothing on the board protects against swapped wires.
4. **Connect the display.** Fold its two cables round the end of the board into
   the `SCREEN` and `LIGHT` connectors.
5. **Glue the display** to the marked area on the screen side, and the battery
   inside its outline on the parts side.
6. **Install the firmware**, once there is some: connect USB, hold BOOT, tap
   RESET, and copy the file to the drive that appears.
7. **Close the case.** Put the button caps into the front shell from inside,
   slide the board in, USB-C first, add the backplate and drive the screws in
   gently by hand: they thread into the plastic, which strips if overtightened.

## Firmware

Not written yet. It will be licensed GPL-3.0-or-later. What the board expects
from it:

| Function | GPIO |
|---|---|
| Buttons A, B, C, unlock | 23, 24, 25, 12 |
| Power hold | 13 |
| Frontlight PWM | 22 |
| Charge status | 17 |
| USB present | 14 |
| Battery voltage (half of it) | 26 (ADC0) |
| Display SCK, MOSI, CS, DC, RST, BUSY | 6, 3, 7, 8, 9, 10 |

- Drive power hold high first thing, or the reader turns off when the button is
  released.
- While USB is plugged in the reader cannot switch itself off, so it needs a
  charging or idle screen.
- Set a longer crystal start-up delay
  (`PICO_XOSC_STARTUP_DELAY_MULTIPLIER=64` in the Pico SDK).
- Shut down at about 3.4–3.5 V: below that the battery reading is no longer
  accurate.
- Charge status is open drain: enable its pull-up only while USB is present.
- The frontlight gets brighter on a fuller battery and on USB; the battery
  reading can be used to keep the levels steady. On USB it reaches about 58 mA,
  so cap the PWM duty at about 85 percent there to stay under the panel's 60 mA.

## Tools

Scripts that build everything (CAD models, STLs, fab files and the pictures) are in
[tools/](tools/README.md): `tools/build.sh` runs them all.

## License

| What | License |
|---|---|
| Hardware: `boards/`, `extra/`, case files | [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt) |
| Firmware (when it exists) | [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt) |

Third-party material keeps its own terms, such as the 3D models in
`boards/koireader/koireader.3dshapes/`, which come from the fab's part library
and the maker's data.
