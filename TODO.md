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
- Confirm the battery's length and its charging temperature range, and which
  side its wires leave from: the wire pads are on the left edge.
- Decide the frontlight resistor: the schematic has 47 Ω, the first estimates
  were for 39 Ω. The bench test above settles it.

## Open questions

- Fonts
- Frontlight: level values and how buttons control it
- How the unlock button works (firmware): hold to lock, press to unlock

## Board

- Layout is drawn (88 × 48 mm, 2 layers). Run a final DRC and a review of the
  routing, silkscreen and 3D view before ordering.
- The USB-C sits 0.2 mm off the board's centre line (x 44.2 instead of 44.0).
  Centring it means re-routing its pad connections.

## Not started

- Case
- Firmware (GPL-3.0-or-later)
