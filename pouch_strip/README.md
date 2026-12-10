# Eight-pixel LED strip pouch

Add-on build for branch `test/led`: an 8-pixel WS2812/NeoPixel RGB strip with DIN
connected to **physical J10 header pin 15 (nRF P0.28)**. This is not P0.15,
which the board uses for UART RX. All original tracked files remain untouched. This build
compiles the original pouch main, radio and onboard display sources, and adds a
strip display wrapper. D9/D10 and the other onboard LEDs retain their old behavior.

## Build / flash

From the repository root:

```bash
./flash.sh pouch_strip --build-only
JLINK_SN=760230901 ./flash.sh pouch_strip
```

`760230901` is the pouch confirmed during setup; change it for another board.
The original `./flash.sh pouch` still builds the original pouch without strip support.
No new ball firmware or radio protocol changes are needed.

## Patterns

| Pouch state | Strip |
| --- | --- |
| Joining / waiting for registration | Yellow fills left to right, then all 8 blink twice, repeating |
| Registered, waiting for play | Player 1: 1 purple pixel; player 2: 2 purple pixels; up to 8 |
| First connected during an active game | Purple player number for 2 seconds, then lives |
| 3 lives | 8 green pixels, steady |
| 2 lives | 8 blue pixels, steady |
| 1 life | 8 red pixels, steady |
| 0 lives | All 8 white pixels, steady, with no flashing |
| Connection lost / rejoining | Yellow joining animation restarts |
| Lives reset | Full green when active; purple player number if still waiting to start |

A drop to 2 or 1 lives plays exactly three all-white flashes (200 ms on /
200 ms off), then settles to the new blue or red lives color. This uses timestamps,
not blocking delays, so radio replies continue. Reset/rejoining cancels an unfinished
flash effect; 0 lives goes directly to steady white with no flashing.
A life loss interrupts the brief purple identity display immediately. The strip
follows lives supplied by the existing ball/pouch protocol. Slot 0 means player 1.
Left-to-right means from the strip's DIN pixel toward the last pixel; physically
mount the strip in that direction. The animation advances every 120 ms.

## Hardware

P0.28 carries **data**, connected to the strip's DIN (not DOUT). Connect board and
strip grounds together and use the strip's appropriate power input/supply; GPIO
15 is not its power source. Color order is GRB. Brightness is 24/255 per active
channel, set by `STRIP_LEVEL` in `src/strip_patterns.h`.

The overlay uses Zephyr's [WS2812 SPI driver](https://docs.zephyrproject.org/latest/build/dts/api/bindings/led_strip/worldsemi%2Cws2812-spi.html)
on SPI1. MOSI is P0.28 (J10 pin 15); P0.31 is reserved as the unused SPI clock
output and must remain unconnected to other components. The UWB radio stays on SPI3.
Only changed frames are sent, after the existing pouch radio step. Sending 8 pixels
takes about 384 microseconds plus reset timing; check normal
roll call and ranging on hardware with the animation running.

## Files and verification

- `CMakeLists.txt`: reuse original sources/configuration and link display wrappers.
- `boards/strip.overlay`: P0.28, 8 pixels, GRB.
- `src/strip_display.c`: preserve the original display calls and update the strip.
- `src/strip_patterns.h`: pure-C state-to-pixel renderer.
- `patterns_test.c`: player IDs, life counts, animation, reset and reconnect tests.

```bash
cc -std=c11 -Wall -Wextra -Werror -Ishared -Ipouch_strip/src pouch_strip/patterns_test.c -o /tmp/pouch_strip_test
/tmp/pouch_strip_test
```

Pattern tests and the Zephyr build passed on 2026-12-04. Hardware colors, physical
sweep direction and radio coexistence still require visual checks. `git diff`
should remain empty for all existing tracked files; only `pouch_strip/` is added.

## Initial hardware check (2026-12-04)

The confirmed connection is physical J10 pin 15 (P0.28), not P0.15/UART RX.
The current build uses hardware SPI1 with the nRF52 reference encoding. Flashing,
strip-driver initialization and normal pouch radio startup succeeded, but the
external strip remains dark in the user's visual checks. Animation/lives rendering
is host-tested; physical LED output is not yet verified. Check the actual DIN,
power and ground wiring and data logic compatibility before calling this complete.
For 5 V pixels, see [NeoPixel logic-level guidance](https://learn.adafruit.com/adafruit-neopixel-uberguide/logic-level).

Subsequent validation: the user confirmed all 8 pixels illuminated white on the
new board `760230923`, then confirmed the pouch-strip game logic worked. The lives
colors were changed to full-strip green (3), blue (2), red (1); updated pattern
tests passed and that build was flashed to `760230923`. The zero-life pattern was subsequently changed to steady white, and player-number
pixels to purple. Roll-call and lives colors are retained.

## Passive buzzer: three beeps with the white hit flashes

For the DIYables three-pin passive buzzer module (VCC, GND, S/SIG/I/O):

| Buzzer pin | Connection |
| --- | --- |
| S / SIG / I/O | Physical J10 pin 19, nRF P0.27 (PWM0 channel 0) |
| VCC | 5 V supply, not a GPIO |
| GND | Common ground with the Qorvo, LED strip and 5 V supply |

Turn power off before wiring and follow the module's printed labels, not an
assumed pin order. This wiring is for a three-pin module with a signal input,
not a bare two-terminal buzzer. The manufacturer lists 3.3 V to 5 V compatibility:
[DIYables passive buzzer module](https://diyables.io/products/passive-buzzer-module).
J10 pin 19 maps to P0.27 in
[Qorvo's pinout table, page 5](https://www.mouser.com/datasheet/2/412/Qovro_7_7_2022_DWM3001CDK_Quick_Start_Guide-2998998.pdf).
The strip remains on J10 pin 15 (P0.28); its SPI clock reserves P0.31.

Each white ON phase also enables a 2500 Hz, 50%-duty hardware PWM tone. Each
white OFF phase silences it. Three 200 ms beeps, separated by 200 ms silence,
precede the new lives color on 3-to-2 and 2-to-1 life changes. Normal roll call,
player-number display, reset, reconnection and zero-life steady white do not beep.
A reset or disconnection during the effect cancels it. The shared timing helper
is host-tested at each ON/OFF boundary; radio replies continue without sleeps.

Volume depends on the module, its rated supply, tone frequency and mounting;
software cannot guarantee a particular loudness. Test on the table away from ears.
The PWM controller is silenced at startup. An audio-driver error is logged without
stopping the game or LED display. Only files in this add-on directory are changed.
