# KoiReader: dimensions for the case

Origin: the board's lower-left corner as seen from the parts side (the side the USB-C, battery and buttons are on).
x goes right, y goes up (the USB-C edge is at the top). All values in mm. The board's KiCad drill/aux origin is set to this corner, and
`kicad-cli pcb export step --drill-origin` writes the 3D model in these coordinates (z = 0 at the underside of the board).

## Board
| | |
|---|---|
| Outline | 88.0 × 46.0, corner radius 2.0 |
| Thickness | 1.0 (2 layers) |
| Mounting holes | 4 × Ø2.7 (M2.5), at x 3.0 / 85.0, y 3.0 / 43.0 (82.0 × 40.0 spacing, 3.0 from every edge). Keep clear of the screw head: Ø5 around each hole |

## Edges
| Part | Position |
|---|---|
| USB-C (top edge) | centre x 44.2, sticks out 1.0 past the top edge (to y 47.0), shell 8.94 wide × 3.26 high above the board |
| Side buttons A, B, C (bottom edge) | centres x 20.0, 44.0, 68.0, 24.0 apart; the actuators are 2.0 wide and their tips end 0.04 past the bottom edge (y -0.04); the switch bodies stand 3.34 above the board's top face |
| Unlock button (top edge) | centre x 23.0, tip 0.04 past the top edge (y 46.04) |
| Reset and boot | on the parts side, pressed from the back, at x 82.2 and 76.55, both at y 33.75 (5.1 × 5.1 switches, 1.5 high) |

Each side button needs a slot in the wall at least 2.0 wide, and the wall should be flush with the board edge.

## Screen side (opposite face)
| | |
|---|---|
| Display glass | 79.0 × 36.7, x 7.2 to 86.2, y 4.65 to 41.35 (centred top to bottom, 4.65 from the top and bottom edges). Glue area is marked in silkscreen |
| Display cable | folds through the open notch on the right edge: the wall is at x 86.2, y 6.25 to 31.35 (opening widens to 5.45 to 32.15 at the edge) |

## Parts side
| | |
|---|---|
| Battery bay | 42.0 × 30.0, x 6.0 to 48.0, y 8.0 to 38.0 (8.0 from the top and bottom edges) |
| Battery wire pads | at the left edge: − at (3.0, 28.5), + at (3.0, 25.0), each pad 1.5 × 3.0 |
