# Ideas for later

Not planned for the current board; picked up only if a respin or a second batch happens.

- **Debug pads.** SWCLK and SWDIO (RP2040 pins 24 and 25) are unconnected, so the board can only be flashed over USB (BOOTSEL). Two test pads would allow SWD debugging. Skipped for now because it complicates the routing and this is a one-off build for self use.
- **USB protection.** A TVS array on D+/D- and a fuse or PTC on VBUS.

## Firmware notes

- **Frontlight current.** R23 is 33 R from VSYS, so the LEDs get about 58 mA on USB (4.7 V), 42 mA at 4.2 V and 21 mA at 3.5 V. The panel is rated 60 mA, so cap the PWM duty at about 85 percent while USB is plugged in.
- **CHRG pin.** TP4054 CHRG is open-drain: enable the internal pull-up on GPIO17. Low means charging.
- **Low battery.** Shut down cleanly at about 3.4 to 3.5 V (read BAT_SENSE); the 3.3 V regulator drops out near 3.4 V. The battery has its own protection circuit as a backstop.
