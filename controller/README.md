# Grow controller, revision 1

A 100 × 100 mm, four-layer board that runs the lights and the pump, with outputs and inputs ready for humidity, cooling, pH and salinity. It works from 12 V DC and has Wi-Fi, a colour display, a knob and two buttons. **It has passed the design checks but has not been built or powered.**

![Bare board, top side](board-top.png)

Files: [schematic](schematic.pdf) · [KiCad 9 project](kicad) · [JLCPCB order files](jlcpcb) · [starter firmware](firmware/grow-controller.yaml)

## Mains stays off this board

The bulbs and the pump are 230 V. The board only switches 12 V. It drives the coils of ordinary DIN-rail relays, and those switch the mains inside their own closed box. That keeps mains away from the display and the person touching the knob. The pump already bought is also 230 V, so mains does reach the tank. See [which pump](#which-pump).

Have the mains side checked by an electrician. It needs:

- A 30 mA residual-current device, and a 6 A type C breaker for the lamps.
- One relay per lamp group, and one for the pump: 12 V DC coil, AgSnO2 contacts, 16 A. Each group of five bulbs can draw about 22 A for an instant, so check the relay's peak current and LED lamp ratings.
- The aluminium enclosure and all exposed metal bonded to protective earth.
- An isolated 12 V supply (SELV), 5 A, kept in the dry.
- The controller and the relay box mounted above the water, with drip loops in the cables.

## Outputs, bottom edge

Each output has a + pin (left) and a switched − pin (right), a flyback diode and a small red light. Limit: 2 A each and 5 A in total. Each group shares one 2 A self-resetting fuse, so the group limit is also 2 A.

| Label | Load assumed | Fuse group | Control |
|---|---|---|---|
| PUMP | Relay coil for the 230 V JN-500, up to 0.1 A. Or a 12 V pump, up to 1 A | Pump | On/off for the relay, speed (PWM) for a 12 V pump |
| LAMP1–4 | One relay coil each, up to 0.1 A, for 5 bulbs of 10 W | Lamps | On/off |
| FAN L | Lamp compartment fan, 0.3 A | Fans | Speed (PWM) |
| FAN A | Fresh air fan, 0.1 A | Fans | Speed (PWM) |
| FAN M | Stirring fan | Fans | On/off |
| HUMID | Relay coil for a humidifier | Spares | On/off |
| AUX1–3 | Dosing pumps, valves or relays | Spares | On/off |

**The pump runs whenever the board has 12 V**, even with no firmware, because roots in a thin film dry out fast. Unplug it while testing on the bench.

### Which pump

The firmware is set for the pump already bought, the 230 V JN-500. A 12 V pump also works on the same board.

| | JN-500, 230 V (default) | 12 V pump |
|---|---|---|
| Wiring | PUMP drives a fifth 12 V relay (coil up to 0.1 A), which feeds a socket for the pump in the mains box | Straight to PUMP, + and − |
| `pump_on_relay` in the firmware | `"true"` | `"false"`. **Never use this with a relay, which would chatter below 100%.** |
| Flow control | Valve and return branch at the pump | Knob. Some pumps restart badly at low speed, so find the lowest reliable one with water |
| No firmware running | Pump runs, because the relay closes | Pump runs |
| Tank | Mains in the tank | Low voltage only |

The planter needs 60 L/h. The JN-500 is rated 600 L/h and 1.25 m. A straight line between those figures gives very roughly 200 L/h at 0.8 m, so fit a tee after the pump. Put one valve on the pipe to the planter and one on the branch that returns the surplus to the tank. Set the planter to 1.0 L/min with a measuring jug and a timer.

With mains in the tank:

- Supply the pump through the 30 mA residual-current device, and test that device with its button before the first fill.
- **Unplug the pump before putting a hand in the water.** Switching it off at the knob is not enough.
- Keep the socket above the water line, and give the cable a drip loop.
- Never run the pump dry. Fit the tank low float switch on DI2.
- Have the electrician check it with the lamps.

## Inputs, top edge

| Label | Use |
|---|---|
| CUT, OUT | Normally closed 12 V thermostat in the lamp compartment. It cuts all four lamp relays without software. **Fit a wire link if you have no thermostat, or the lamps cannot turn on.** |
| DI1 | Switch or pulse input. Suits a flow meter. |
| DI2 | Tank low. Float switch that closes when the tank is low. |
| DI3 | Spare switch input |
| LEAK | Two bare wires in the floor tray |
| 1W, G, 5V | DS18B20 temperature probes. Several can share the wires. |
| AI1, AI2 | 0 to 5 V signals |
| 12V, G, A, B | RS-485 bus for industrial sensors. Bridge the solder jumper beside it only if the board is at the end of a long cable. |
| IR | Infrared LED that imitates an air conditioner's remote |
| I2C (right edge) | Two Qwiic sockets, for example for a humidity sensor |

Use isolated pH and salinity probes, over RS-485 or I2C. Probes in the same water disturb each other through a shared ground. For the air conditioner use IR, not a relay, because its compressor needs about three minutes between starts.

The unfitted 2 × 4 header at the left carries 12 V, 5 V, 3.3 V, ground, I2C and one spare line.

## Controls

The LIGHTS button adds one lamp group per press, in the order 1, 4, 2, 3, then turns all off. The schedule starts with two groups, so if you buy only ten bulbs, fit them in groups 1 and 4. BACK returns the lights to their schedule. Pushing the knob starts or stops the pump. Turning it sets the speed of a 12 V pump and does nothing with a 230 V one. The same controls are on a web page on your phone. The starter firmware stops the pump and beeps when the tank is low or the floor is wet.

The firmware is an [ESPHome](https://esphome.io) configuration. It compiles with ESPHome 2026.12.3 and fills 28% of its flash space. It has not been run on a board. Copy `secrets.example.yaml` to `secrets.yaml`, fill it in, and flash over USB-C.

## Mounting

Measured from the top left corner of the board, in mm, seen from the front:

| Item | Position |
|---|---|
| Board holes, M3 | (4, 4) (96, 4) (4, 96) (96, 96) |
| Display holes, M3, 11 mm spacers | (15, 13.5) (15, 57.5) (91.08, 13.5) (91.08, 57.5) |
| Display window, 57.6 × 43.2 | from (21.3, 13.9) to (78.9, 57.1) |
| LIGHTS, knob, BACK centres | (36, 69) (55, 69) (74, 69) |

The display is a separate 2.8 inch ILI9341 module, sold as MSP2806 (no touch) or MSP2807 (touch, not used). It plugs into the socket at the right. Its face sits about 15.5 mm above the board, or 16.6 mm for the MSP2807. The buttons reach 17 mm. Keep metal at least 15 mm from the bare left edge, where the antenna is.

## Ordering from JLCPCB

Nothing has been ordered. Upload `gerbers.zip`: 4 layers, 1.6 mm. Choose Economic assembly on the top side, then upload `bom.csv` and `placement.csv`. Every part was in stock and allowed for Economic assembly on 31 December 2026.

| Item, for 5 bare boards with 2 assembled | Estimate |
|---|---:|
| Parts for 2 boards | $31 |
| Loading 17 non-basic parts at $3.07 | $52 |
| Setup, stencil, hand soldering and placement check | $18 |
| **Before the bare boards, shipping and tax** | **about $101** |

The fees come from JLCPCB's [price page](https://jlcpcb.com/help/article/pcb-assembly-price). Use their quote for the real total. Assembling all 5 raises the parts to about $76 and barely changes the fees. In the preview, check that pin 1 of every chip, the diode stripes and the "+" of the big capacitor match the board.

You also need the display module, the 12 V supply, the relays, spacers and a knob.

## What was checked

- KiCad electrical rules: no errors or warnings.
- KiCad board rules, set stricter than JLCPCB's limits: no errors, no open connections, and board and schematic agree. Two warnings remain, for the outline of the USB socket at the board edge.
- Every footprint was fitted to JLCPCB's own. The largest pad difference is 0.3 mm, on larger pads.
- Not checked: temperature rise, radio range, electrical noise, and anything on real hardware.

To test the first board, power it from USB with nothing else connected. Then use a 12 V supply limited to 0.5 A, still without loads. Connect loads one at a time.

To change the design, edit `src/parts.py` and `src/layout.py`, then run `build.sh`.
