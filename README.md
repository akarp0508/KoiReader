# KoiReader

A minimal pocket e-book reader: a custom RP2040 board, a 2.9″ e-ink display
with a frontlight, and a 3D-printed case. It is the final version of an
[earlier prototype](https://github.com/akarp0508/badger-ereader) built on the
Pimoroni Badger 2040, very similar to it, with some improvements. Open source
hardware, designed with heavy AI assistance.

![The assembled reader](docs/reader-front.png)

**Status:** the board is designed and the case is modelled. Neither has been
made or printed yet, and there is no firmware. The pictures are renders of the
models. Open items are in [TODO.md](TODO.md).

## What it is and how to use it

A reader that fits in a very small pocket, holds several books and does one
thing. It has no Wi-Fi or Bluetooth: books go over the USB cable.

The behaviour below is the plan the firmware will follow.

| Control | Where (seen from the screen) | What it does |
|---|---|---|
| A, B, C | bottom edge, left to right | set in firmware, for example next page, previous page and menu |
| Unlock | top edge, right | guards against presses in a pocket; how exactly is not decided |
| USB-C | top edge, middle | charges the battery and loads books |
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

A 2-layer, 1.0 mm board of 88 × 48 mm in `boards/koireader/` (KiCad).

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

The panel's four LEDs take at most 60 mA at 2.8–3.3 V. A 47 Ω resistor from the
battery rail sets the maximum, and PWM dims below it.

These are estimates, not measurements: the panel specification gives no
brightness figure.

| Level | Average current | Screen brightness |
|---|---|---|
| Very low, about 3% | under 1 mA | 2–4 cd/m² |
| Low, about 10% | 2.5 mA | 8–17 cd/m² |
| Medium, about 35% | 7.5 mA | 25–45 cd/m² |
| High, 100% | 21 mA | 65–135 cd/m² |

Currents are for a battery at 3.8 V. The maximum is about 29 mA on a full
battery, and about 39 mA typical (47 mA worst case) on USB. Low should be
enough to read in total darkness.

### Battery life

Rough estimates, not measurements: nothing has been built yet.

**Assumptions**
- 560 mAh cell, of which about 475 mAh is usable before the 3.4–3.5 V shutdown
- With the light off, the firmware cuts the power as soon as the page is drawn
- 35 mA while awake for a page turn (microcontroller, flash and display
  together; only the display's 3 mA comes from a datasheet)
- A full refresh keeps the reader awake for 3.5 s and a fast one for 2 s,
  including start-up (the display takes 3 s and 1.5 s of that)

**Light off**

| Refresh | Per page turn | Page turns per charge | Reading, a page every 30 s |
|---|---|---|---|
| Full | 0.034 mAh | about 14,000 | about 115 hours |
| Fast | 0.019 mAh | about 24,000 | about 200 hours |

Fast refreshes leave ghosting, so the display maker advises a full one after
every five, which puts real use between the two rows.

**Light on**

The reader has to stay awake to drive the light, assumed to cost 20 mA on top
of the LEDs.

| Level | Total current | Reading time |
|---|---|---|
| Very low | 21 mA | about 22 hours |
| Low | 22.5 mA | about 21 hours |
| Medium | 27.5 mA | about 17 hours |
| High | 41 mA | about 11 hours |

At the lower levels the microcontroller uses far more than the light, so
slowing its clock while it waits is the biggest saving available.

**Switched off:** a few µA to about 20 µA, about as much as the battery loses
by itself.

**How long a charge lasts**

| Pages a day | Light off, full refresh | Light off, fast refresh | Light on low |
|---|---|---|---|
| 25 | about 8 months | about 11 months | about 12 weeks |
| 100 | about 3.5 months | about 5 months | about 3 weeks |
| 250 | about 7 weeks | about 12 weeks | about 10 days |

These add 1 mAh a day for the switched-off drain and the battery's
self-discharge together. "Light on low" assumes 30 s of reading per page.

## Case

Two printed halves, about 91.6 × 51.6 × 10.6 mm, held together by four M2 × 6
screws with thin flat heads. The models are in `mech/` (SolidCraft).

![Screws, front half, display, board, button caps, battery and back half](docs/reader-exploded.png)

- **Front half:** the display window, with the screen glued behind it.
- **Back half:** room for the battery, which is glued in, and a lip that
  locates the two halves.
- **Buttons:** four separate caps for A, B, C and unlock. The unlock cap sits
  below the surface so it is hard to press by accident.
- **RESET and BOOT:** flexible tongues cut into the back plate, so there are no
  extra parts.
- **Printing:** 0.2 mm layers. Print each half with its outer face down and
  the button caps lying flat on their bottom face. No supports should be
  needed; the screw counterbores have bridging layers built in.

| File | What it is |
|---|---|
| `koireader_case.sc` | both halves and the button caps, driven by named parameters |
| `koireader_assembly.sc` | case, board, screen, battery and screws together |
| `hardware/` | the board (exported from KiCad), screen, battery and screw models |

## Firmware

Not written yet. It will be licensed GPL-3.0-or-later. What the board expects
from it:

| Function | GPIO |
|---|---|
| Buttons A, B, C, unlock | 12, 13, 14, 25 |
| Power hold | 15 |
| Frontlight PWM | 22 |
| Charge status | 23 |
| USB present | 24 |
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
  reading can be used to keep the levels steady.

## Tools

Scripts that export the fab files and redraw the pictures are in
[tools/](tools/README.md).

## License

| What | License |
|---|---|
| Hardware: `boards/`, `extra/`, case files | [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt) |
| Firmware (when it exists) | [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt) |

Third-party material keeps its own terms, such as the 3D models in
`boards/koireader/koireader.3dshapes/`, which come from the fab's part library
and the maker's data.
