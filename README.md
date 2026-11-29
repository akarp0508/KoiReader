# koireader

A minimal pocket e-book reader on a custom PCB: the final version of an earlier
prototype, very similar to it, with some improvements.

Status: schematic has the microcontroller, USB-C, power and buttons. Display and
frontlight are not drawn. No board yet.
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
- The fab assembles the surface-mount parts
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
| Charger | MCP73832 |
| Power switching | USB or any button turns the regulator on, the MCU holds it on |
| Battery | Akyga 560 mAh LiPo with protection, about 40 × 30 × 5 mm, bare wires |
| Charge current | About 100 mA, within the cell's nominal 0.2C (112 mA; maximum 0.5C) |

## Open questions

- Fonts
- Frontlight: level values, how buttons control it, and its drive circuit
- Buttons: which edge, and which switch
- Battery: confirm the cell's length and its charging temperature range
