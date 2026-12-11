# Ideas for later

Not planned for the current board; picked up only if a respin or a second batch happens.

- **Debug pads.** SWCLK and SWDIO (RP2040 pins 24 and 25) are unconnected, so the board can only be flashed over USB (BOOTSEL). Two test pads would allow SWD debugging. Skipped for now because it complicates the routing and this is a one-off build for self use.
- **USB protection.** A TVS array on D+/D- and a fuse or PTC on VBUS.
