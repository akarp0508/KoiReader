# TODO

Pending decisions and checks, roughly in order.

## Before ordering the board

- Parts with a per-part loading fee at the fab ("extended" class): RP2040,
  TYPE-C-31-M-12 USB-C, Hirose FH34SRJ 24 and 6 pin, Alps SKRTLAE010 side
  buttons, ME6211 regulator, USBLC6-2SC6, FNR4030S470MT inductor. Also re-check
  the crystal, booster diodes and frontlight resistor. Decide whether to accept
  the fees or swap parts.
- Re-check the "Side button pegs" rule in `koireader.kicad_dru`: it sits inside
  the block Backplane regenerates and was dropped once.
- Frontlight bench test: feed the panel's light about 1, 3 and 9 mA from a
  bench supply through a resistor, in a dark room, staying below 60 mA and
  3.3 V. Check brightness and evenness, then settle the levels and the
  resistor.
- Confirm the battery's length and its charging temperature range.

## Open questions

- Fonts
- Frontlight: level values and how buttons control it
- Buttons: which edge
- How to lock and unlock

## Board

- Layout is drawn (88 × 46 mm, 2 layers). Run a final DRC and a review of the
  routing, silkscreen and 3D view before ordering.

## Not started

- Case
- Firmware (GPL-3.0-or-later)
