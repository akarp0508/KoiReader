# koireader

A minimal pocket e-book reader on a custom PCB: the final version of an earlier
prototype, very similar to it, with some improvements.

Status: first full draft of the schematic. No board yet.
The KiCad project is in `boards/koireader/`.

## Goals

- Fits snugly in a pocket, even a very small one
- Long battery life: powered only while turning a page, the e-ink holds the image
- Page remembered across power-offs
- Lock against accidental presses in a pocket
- Full UTF-8 text, with bitmap fonts
- Interface made of icons, not words
- Books converted from EPUB, PDF or text on a PC and loaded over USB

## Improvements over the prototype

- More memory
- Several books at once
- Handier buttons
- Frontlight
- Battery charging

## Design decisions

- Custom PCB
- PCB ordered from the fab: every component on it must be in the fab's stock
- USB-C connector
- Three buttons on an edge, pressed from the side: next page, previous page,
  menu or lock
- RP2040 microcontroller: enough for the job, and a simpler design than the
  RP2350
- No Wi-Fi or Bluetooth: it keeps the device minimal, and a cable is fine
- Display: Good Display GDEY029T94-FL03, 2.9″ e-ink, 296×128, with a
  frontlight
- Read in landscape
- Frontlight with a few brightness levels, dimmed by PWM
- Off after 2 minutes without a button press
- Face smaller than the Badger 2040 (about 85 × 48 mm), with a balance between
  face size and thickness
- Every character shows, laid out left to right, with basic line breaks for
  Chinese and Japanese
- 3D-printed case in two halves
- The fab assembles all parts; only the battery wires are soldered by hand.
  Parts without a loading fee are preferred
- No battery connector: the cell's wires are soldered to two pads by hand
- Books stored in 16 MB of onboard flash, no SD card
- LiPo battery of about 600 mAh: the frontlight is for occasional use
- Fresh project, designed with heavy AI assistance

## Draft plan

A starting point only. No part number is decided.

| Area | Draft |
|---|---|
| Flash | 16 MB QSPI (W25Q128) |
| Clock | 12 MHz crystal (ABM8-272-T3) |
| Power | LiPo or USB, 3.3 V from a linear regulator (ME6211) |
| Charger | TP4054 |
| Power switching | USB or any button turns the regulator on, the MCU holds it on |
| Battery | Akyga 560 mAh LiPo with protection, about 40 × 30 × 5 mm, bare wires |
| Buttons | Alps SKRTLAE010, side push, 1.6 N |
| Display circuit | The panel datasheet's reference circuit with an AO3400A switch, over SPI |
| Display connectors | Hirose FH34SRJ, 24 and 6 pins, contacts on both sides |
| Frontlight drive | Resistor from the battery rail (39 Ω), switched by PWM |
| Parts with a loading fee | RP2040, crystal, USB-C, two display connectors, inductor, side buttons, USB protection, regulator, booster diodes, frontlight resistor |
| Charge current | About 100 mA, within the cell's nominal 0.2C (112 mA; maximum 0.5C) |

## Frontlight

The panel's four LEDs take at most 60 mA at 2.8–3.3 V. A 39 Ω resistor from the
battery rail sets the maximum, and PWM from the MCU dims below it.

Estimates, not measured. The panel specification gives no brightness figure.

| Level | Average current | Screen brightness |
|---|---|---|
| Very low, about 3% | under 1 mA | 2–5 cd/m² |
| Low, about 10% | 3 mA | 10–20 cd/m² |
| Medium, about 35% | 9 mA | 30–55 cd/m² |
| High, 100% | 26 mA | 80–165 cd/m² |

- Currents are for a battery at 3.8 V. The maximum is about 35 mA on a full
  battery, and about 47 mA typical (56 mA worst case) on USB.
- The firmware can use the battery reading to keep the lower levels steady.
- Low should be enough to read in total darkness.

**Test before ordering the board:** feed the panel's light about 1, 3 and 9 mA
from a bench supply through a resistor, in a dark room, staying below 60 mA and
3.3 V. Check brightness and evenness, then settle the levels and the resistor.

## Open questions

- Fonts
- Frontlight: level values and how buttons control it
- Buttons: which edge
- How to lock and unlock
- Battery: confirm the cell's length and its charging temperature range
