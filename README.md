# KoiReader

A minimal pocket e-book reader on a custom PCB, with an RP2040 and a 2.9″
e-ink display. It is the final version of an earlier prototype, very similar to
it, with some improvements. Open source hardware, designed with heavy AI
assistance.

**Status:** schematic and board layout are drawn (a 2-layer, 1.0 mm board of
88 × 48 mm) and the case is modelled. Neither has been made or printed yet,
and there is no firmware. Open items are in [TODO.md](TODO.md); the design
review is in [extra/review.md](extra/review.md).

| Folder | What is in it |
|---|---|
| `boards/koireader/` | KiCad project |
| `mech/` | SolidCraft models: the case, the assembly, and the board, screen and battery in `mech/hardware/` |

| Parts side | Screen side |
|---|---|
| ![Parts side](docs/board-top.png) | ![Screen side](docs/board-bottom.png) |

## What it should be

- Fits snugly in a pocket, even a very small one
- Long battery life: powered only while turning a page, the e-ink holds the image
- Page remembered across power-offs
- Lock against accidental presses in a pocket
- Full UTF-8 text, with bitmap fonts
- Interface made of icons, not words
- Books converted from EPUB, PDF or text on a PC and loaded over USB
- Improvements over the prototype: more memory, several books at once, handier
  buttons, frontlight, battery charging

## Assumptions

Decisions taken so far. Any of them can change.

**Hardware**
- RP2040: enough for the job, and a simpler design than the RP2350
- No Wi-Fi or Bluetooth: it keeps the device minimal, and a cable is fine
- Display: Good Display GDEY029T94-FL03, 2.9″ e-ink, 296×128, with a frontlight
- Four side-pressed buttons, all on the parts side: A, B and C on the bottom
  edge (their functions are set in firmware, for example next page, previous
  page and menu) and an unlock button on the top edge. Reset and boot buttons
  on the back
- USB-C connector
- Books stored in 16 MB of onboard flash, no SD card
- LiPo battery of about 600 mAh (the frontlight is for occasional use), with no
  connector: its wires are soldered to two pads by hand

**Manufacturing**
- Custom PCB from a fab that assembles it: every component must be in the fab's
  stock, and parts without a loading fee are preferred
- Only the battery wires are soldered by hand
- 3D-printed case in two halves: printed A, B, C and unlock button caps, and
  flexible tongues in the back plate for reset and boot
- Board of 88 × 48 mm, about the size of the Badger 2040's face (85 × 48 mm):
  3 mm longer. The case is about 91.6 × 51.6 mm

**Behaviour**
- Read in landscape
- Every character shows, laid out left to right, with basic line breaks for
  Chinese and Japanese
- Frontlight with a few brightness levels, dimmed by PWM
- Off after 2 minutes without a button press

## Draft plan

A starting point only. No part number is decided.

| Area | Draft |
|---|---|
| Flash | 16 MB QSPI (W25Q128) |
| Clock | 12 MHz crystal (YXC X322512MSB4SI) |
| Power | LiPo or USB, 3.3 V from a linear regulator (ME6211) |
| Charger | TP4054 |
| Power switching | USB or any button turns the regulator on, the MCU holds it on |
| Battery | Akyga 560 mAh LiPo with protection, about 40 × 30 × 5 mm, bare wires |
| Buttons | Alps SKRTLAE010, side push, 1.6 N: A, B, C and unlock |
| Display circuit | The panel datasheet's reference circuit with an AO3400A switch, over SPI |
| Display connectors | Hirose FH34SRJ, 24 and 6 pins, contacts on both sides |
| Frontlight drive | Resistor from the battery rail (47 Ω), switched by PWM |
| Charge current | About 100 mA, within the cell's nominal 0.2C (112 mA; maximum 0.5C) |

## Frontlight

The panel's four LEDs take at most 60 mA at 2.8–3.3 V. A 47 Ω resistor from the
battery rail sets the maximum, and PWM from the MCU dims below it.

Estimates, not measured. The panel specification gives no brightness figure.
They were first worked out for a 39 Ω resistor and scaled to the 47 Ω in the
schematic.

| Level | Average current | Screen brightness |
|---|---|---|
| Very low, about 3% | under 1 mA | 2–4 cd/m² |
| Low, about 10% | 2.5 mA | 8–17 cd/m² |
| Medium, about 35% | 7.5 mA | 25–45 cd/m² |
| High, 100% | 21 mA | 65–135 cd/m² |

- Currents are for a battery at 3.8 V. The maximum is about 29 mA on a full
  battery, and about 39 mA typical (47 mA worst case) on USB.
- The firmware can use the battery reading to keep the lower levels steady.
- Low should be enough to read in total darkness.

## License

| What | License |
|---|---|
| Hardware: `boards/`, `extra/`, case files | [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt) |
| Firmware (when it exists) | [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt) |

Third-party material keeps its own terms, such as the 3D models in
`boards/koireader/koireader.3dshapes/`, which come from the fab's part library
and the maker's data.
