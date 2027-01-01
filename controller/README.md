# Grow controller, revision 3

One box with one mains plug that runs everything. It holds the 12 V supply, the fuses, the relays for the lamps, pump and humidifier, and a Wi-Fi touch screen. Sensors plug in along one edge. **It has passed the design checks but has not been built or powered.** Revision 3 does the same job as revision 2 for less money. Do not order revisions 1 or 2.

![Bare board, top side](board-top.png)

Files: [schematic, 12 pages, start at page 1](schematic.pdf) · [KiCad 9 project](kicad) · [JLCPCB order files](jlcpcb) · [firmware](firmware/grow-controller.yaml)

The board is 156 × 126 mm. The top strip carries 230 V. The rest is 12 V or less.

## Safety: read this first

The upper part of this board carries 230 V, and the pump puts mains in the water. A mistake here can kill.

- **Unplug the box before opening it.** The switch is not enough.
- **Never have USB and mains connected with the lid off.** Flash and set up the firmware with the box unplugged, powered from USB.
- **Unplug the pump before putting a hand in the water.**
- Feed the box through a 30 mA residual-current adapter at the wall, as well as the home's own. Press its test button every month. The lamp sockets now share the humid air with the plants, and one damp socket can trip it, which also stops the pump. If it trips, unplug the box and dry the sockets before resetting it. Choose one that stays on after a power cut. Many portable ones trip at every power cut, and then the pump stays off until someone resets it.

**You can do** the 12 V side, the sensors, the screen and the firmware. **A qualified electrician should do or check**, before the first plug-in:

1. The mains wiring in the box: ferrules, strain relief, and no loose strand that can reach the 12 V side.
2. Earth: from the inlet to every socket, the board's 0V-EARTH hole, the aluminium enclosure, the lamp tray and the BROR frame. Measure its continuity.
3. An insulation test at 500 V DC between live and neutral joined, and earth. Joining live and neutral keeps the varistor out of the test. Never test the 12 V side at 500 V.
4. The residual-current device, tested with an instrument.

What the design does about it:

- At least 8 mm between mains and 12 V everywhere, enforced by a board rule. The relays and the supply are the only parts that cross that gap.
- A 4 A slow fuse for everything and a 2 A slow fuse for the 12 V supply. Total load is therefore limited to about 900 W. Your lamps at 10 W each, the pump and a humidifier use about 250 W at most.
- An inrush limiter on each lamp group. Groups also start 0.3 s apart.
- The 12 V side is tied to protective earth, so a fault trips the residual-current device instead of making the sensors live.
- A hardware thermostat loop that cuts all four lamp relays without software. The enclosure also has a thermal fuse in each lamp live.

## Air conditioner

Portable units are controlled by imitating their remote. The board has a plug for a stick-on infrared emitter and a small receiver (IR RX) that learns the codes of any remote. **Do not plug the air conditioner into this box**: its compressor is too much for the board. It keeps its own wall socket.

[The Wallapop listing](https://es.wallapop.com/item/aire-acondicionado-portatil-1330827250) does not mention a remote or the model. Before buying, ask the seller:

1. Does it include the remote, and does the remote work?
2. What is the exact model on the label?

If it has a remote, it should work. If it has only push buttons and no remote, this box cannot control it. If it has turning knobs that stay in place, a 16 A Wi-Fi plug can switch it, with at least 5 minutes between starts.

To learn a remote, follow the steps at the top of [ac-infrared.yaml](firmware/sensors/ac-infrared.yaml). It cools to 18 °C while the lamps are off. While they are on, it only starts above 32 °C, because their heat warms the plants. The controller cannot see whether the air conditioner obeyed, so watch the air temperature.

## Sensors to buy later

Plug the sensor in, remove the `#` from its line in [grow-controller.yaml](firmware/grow-controller.yaml), and update over Wi-Fi. Prices are in US dollars, before shipping and tax, on 31 December 2026 or the last stored copy of the page.

| Measures | Buy | Plug | Price |
|---|---|---|---:|
| Air humidity and temperature. Also runs the humidifier | [SHT30 mesh probe, Adafruit 4099](https://www.adafruit.com/product/4099) | I2C | $24.95 |
| Air at the lamps, and water temperature (two probes) | [DS18B20 waterproof](https://www.adafruit.com/product/381) | TEMP | not checked |
| pH | [DFRobot SEN0169-V2](https://www.dfrobot.com/product-2069.html) | PH | $64.90 |
| Isolator for the pH probe. **Needed if you also fit EC** | [DFRobot DFR0504](https://www.dfrobot.com/product-1621.html) | between the pH kit and PH | $19.90 |
| Salinity (EC), 0 to 2.2 mS/cm | [DFRobot SEN0451](https://dfrobot.com/product-2565.html) | EC | $199.00 |
| CO2 | [SCD-41 Adafruit 5190](https://www.adafruit.com/product/5190), plus a Qwiic cable with bare wire ends | I2C | not checked |
| Tank level | Any float switch that closes when the tank is low | TANK | |
| Water on the floor | Two bare wires in the floor tray | FLOOR | |

- **Buy the lamp temperature probe and the float switch now.** The rest can wait.
- **Avoid the cheaper DFRobot kits SEN0161 and DFR0300.** Their probes are for the laboratory and must not stay in the water. The two above are made to stay in.
- pH and EC probes in the same tank disturb each other through their shared supply. The isolator breaks that path.
- pH and EC must be calibrated with reference solutions. Until then their readings are wrong. DFRobot gives the pH probe a life of over half a year, so expect to replace it.
- The EC kit is the expensive one. A handheld EC meter does the job until you want dosing.
- The pH and EC plugs click in. If the wire colours do not match G, 5V, S on the board, swap the outer two. A reversed plug should not damage the board. The other sensors have bare wires that go into a pull-out screw plug.
- The SHT30 colours on Adafruit's page: brown or red to 3V3, black to G, green or blue to SDA, yellow to SCL. If it is not found, swap the last two.
- The I2C plug takes two sensors: put both wires in the same screw.
- One RS485 plug is free for industrial probes. It is a bus, so several can share it. No firmware is written for those yet.

## Plugs, sensor edge

| Label | Pins | Use |
|---|---|---|
| IR EMITTER | 5V, IR−, 5V, IR− | One or two infrared emitters for the air conditioner. Cut the 3.5 mm plug off the cable |
| PH, EC | G, 5V, S | Probe kits above |
| I2C | 3V3, G, SDA, SCL | SHT30 probe, CO2 board |
| RS485 | 12V, G, A, B | Industrial sensors |
| TEMP | 3V3, DQ, G, G | All DS18B20 probes together |
| TANK, FLOOR | LVL, G and LEAK, G | Float switch and leak wires |
| LAMP CUTOUT | OUT, BACK, G, G | Normally closed thermostat of about 50 °C under the lamp tray, between OUT and BACK. **Fit a wire link if you have none, or the lamps cannot turn on** |
| DOSING | 12V, 1−, 12V, 2− | Two 12 V dosing pumps. Each stops by itself after 5 s |
| FANS | 12V, LAMP−, AIR−, MIX− | MIX: stirring fan in the chamber, always on, keeps the lamp sockets drier. AIR: fresh air fan, runs with the lamps. LAMP: spare, follows the lamps |

The box's own 12 V supply gives 1.6 A in total.

## Mains terminals, opposite edge

LAMP1 to LAMP4 lives, two shared N, then L and N for PUMP, HUMIDIFIER and SPARE, then MAINS IN. There are no earth terminals on the board: join all earths with lever connectors at one earth bolt.

The pump relay closes whenever the box has power, even with no firmware, because roots in a thin film dry out fast. With firmware, the pump stops when the tank is low or the floor is wet.

## The box

Use a plastic box of **300 × 220 × 120 mm**, such as [Gewiss at Obramat](https://www.obramat.es/productos/caja-de-registro-electrico-estanca-300x220x120mm-para-superficie-de-exterior-con-tapa-de-tornillo-25119051.html), €24.50 in the last stored copy of the page. The 240 × 190 × 90 mm one costs €6.25 and holds the board, but leaves no safe room for the sockets.

Stand it on the shelf above the enclosure with the lid facing forward.

- Turn the board so its sensor edge faces right and its mains edge faces left. It then takes 126 mm of width and 156 mm of height.
- **Left side:** switched inlet, sockets for pump, humidifier and spare, and an M20 gland for the lamp cable. Earth bolt here too.
- **Right side:** glands or a slot for the 12 V and sensor cables and the infrared cable. USB needs no opening, because later updates go over Wi-Fi.
- **Lid:** 58 × 44 mm window for the screen. Check it against the module you receive.
- **Bottom:** nothing. Give every cable a drip loop.
- Keep mains and sensor wires on their own sides, tied down.
- Keep the antenna end of the board clear of metal..

Mounting holes, M3, in mm from the top left corner in the picture above:

| Hole | Position |
|---|---|
| Plain | (4.5, 21) (118, 4.4) (152, 24) (4.5, 97) |
| 0V-EARTH | (151, 97.5) |

Use **nylon** spacers and screws, at least 10 mm tall, for the plain holes. The 0V-EARTH hole takes a metal screw, a ring terminal and a wire to the earth bolt.

Lamp cable: seven-core flexible, 1 mm². Four lives, one neutral, one earth, one unused.

## Shopping list

| Item | Notes |
|---|---|
| ESP32-S3-DevKitC-1, 8 or 16 MB, with pins fitted | Clones come in two widths, and both fit: use whichever lower row matches |
| 2.8 inch touch screen MSP2807 (ILI9341, XPT2046, 14 pins) | Not the MSP2806, which has no touch |
| 14 female to male jumper wires, 20 cm | Screen to the first 14 holes of the SCREEN socket, pin 1 to pin 1. The VCC end is marked |
| **Eight screw plugs KF2EDGK-3.5-4P** | They push into the sensor edge and are not included with the board. The same plug is [Degson 15EDGK-3.5-04P at TME](https://www.tme.eu/en/details/15edgk-3.5_4p/pluggable-terminal-blocks/degson-electronics/15edgk-3-5-04p-14-00a-h/), $0.92 each from five |
| Box, 300 × 220 × 120 mm | Above |
| Switched C14 panel inlet and an earthed C13 cable, 10 A | Two-pole switch |
| Three panel Schuko sockets, 16 A | For example [RS PRO 2144096](https://es.rs-online.com/web/p/bases-y-clavijas-industriales/2144096), €23.39 with tax. Its page gives 116 mm depth, so measure first. Cheaper: three short cables through glands, each with an in-line Schuko socket |
| 30 mA plug-in residual-current adapter | [Brennenstuhl 1290631](https://www.kelkoo.es/gtin/03281852906314) was €26.99. I could not confirm how it behaves after a power cut |
| Fuses, 5 × 20 mm, ceramic, 250 V: T4A and T2A | Buy spares. Do not fit larger ones |
| Seven-core 1 mm² cable, M20 gland, 1 mm² wire, ferrules, lever connectors, M4 earth bolt with toothed washers | |
| Nylon M3 spacers and screws | |
| Infrared emitter on a 3.5 mm cable | Only for the air conditioner |
| Normally closed thermostat, DS18B20, float switch | Lamp tray, top of the chamber and tank |

## Ordering from JLCPCB

Nothing has been ordered. Upload `gerbers.zip`: 4 layers, 1.6 mm. Choose Economic assembly on the top side, two boards assembled, then upload `bom.csv` and `placement.csv` from **one** of these folders.

| Estimate for 2 assembled boards | [all-soldered](jlcpcb/all-soldered) | [hand-solder](jlcpcb/hand-solder) |
|---|---:|---:|
| Parts | $32 | $23 |
| Loading fees, $3.07 per non-basic part type | 14 types, $43 | 4 types, $12 |
| Setup, stencil, joints | $21 | $15 |
| **JLCPCB, before the bare boards, shipping and tax** | **$96** | **$50** |
| Parts you buy for one unit, with VAT | none | about $20, plus shipping |
| Joints you solder per unit | none | about 140 |

Revision 2 was $117. The fee is per part type, not per piece, so revision 3 uses fewer types: standard parts where JLCPCB has them, and one size of plug and fuse. The fees come from JLCPCB's [price page](https://jlcpcb.com/help/article/pcb-assembly-price). Use their quote for the real total. The board is larger than their cheapest size and I could not get a price for it. Try 2 layers in the quote only to compare: this design needs 4.

**Which one:** hand soldering saves about $46 at JLCPCB and roughly $15 to $25 in the end. You need an order from a European shop for the screw plugs anyway, so its shipping is mostly already paid.

JLCPCB still solders the supply and the relays in both sets. Bought singly in Europe, the relays cost about [€2 each at Farnell](https://es.farnell.com/omron/g5nb-1a-e12dc/rel-spst-125vac-30vdc-3a/dp/1333632) and the supply [€7.50 at TinyTronics](https://www.tinytronics.nl/en/power/power-supplies/12v/hi-link-pcb-power-supply-12vdc-1.6a-hlk-20m12), more than JLCPCB charges with its fee.

**Do not buy the loose parts from China.** Since 2026 the EU adds €3 duty and €2 handling, plus VAT, for [each type of product](https://importcalculator.com/guide/eu-3-euro-duty) in a small parcel. That costs more than the parts.

### Parts to solder yourself

For one unit, with prices from TME before VAT. Check the stock when you order.

| Position | Qty | Part | Each |
|---|---:|---|---:|
| J1 to J7, mains terminals, 7.5 mm | 7 | [Degson DG128-7.5-02P](https://www.tme.eu/en/details/dg128-7.5-02p14/pcb-terminal-blocks/degson-electronics/dg128-7-5-02p-14-00z-h/) | $0.52 |
| Sensor edge, 3.5 mm, right angle | 8 | [Degson 15EDGRC-3.5-04P](https://www.tme.eu/en/details/15edgrc-3.5_4p/pluggable-terminal-blocks/degson-electronics/15edgrc-3-5-04p-14/) | $0.45 |
| F1, F2, fuse holders 5 × 20 mm | 2 | [PTF/15](https://www.tme.eu/en/details/zhl15/pcb-fuseholders/stelvio-kontek/ptf-15/), sold in fives. Its pins are 0.3 mm wider apart, so ease them in | $0.43 |
| RT1 to RT4, inrush limiters 10 Ω, 3 A | 4 | [TDK B57235S0100M](https://www.tme.eu/en/details/b57235s0100m000/protection-ntc-thermistors/tdk/). Bend its legs to the holes, sleeve them, and stand it 5 mm off the board, because it runs hot | $0.60 |
| RV1, varistor | 1 | 10D561K (10 mm, 350 V AC) | |
| Sockets for the module and the screen | 3 | Female strip, 2.54 mm, 22 holes. Fit only one of the two lower module rows | |
| PH, EC sockets | 2 | [JST S3B-PH-K-S](https://www.tme.eu/en/details/s3b-ph-k-s/raster-signal-connectors-2-00mm/jst/s3b-ph-k-s-lf-sn/). Can wait until you buy the probes | $0.13 |
| IR RX, infrared receiver | 1 | [TSOP38238](https://www.tme.eu/en/details/tsop38238/ir-receiver-modules/vishay/). Only for the air conditioner | $0.64 |
| BZ1, buzzer 5 V, 12 mm, with its own tone | 1 | TMB12A05 | |
| C1, 470 µF 25 V, 10 mm wide, 5 mm pitch | 1 | Any low impedance, 105 °C | |

Parts without a price are my estimate in the $20 total. Solder the low parts first. Mind the + of C1 and BZ1. Point the wire openings of all terminals at the board edge. On the mains side, use full, shiny joints, trim the legs, and clean off the flux. Have the electrician look at these joints too.

### Check the preview

- The wire openings of the seven mains terminals face the board edge. If not, turn them 180 degrees, which fits the same holes.
- Pin 1 of every chip, the diode stripes and the "+" of the big capacitor and buzzer match the board.

## First start

1. Bare board on the bench, no mains. Plug in the ESP32 module and the screen, and power it from USB. Relays cannot close, because they need 12 V.
2. Copy `secrets.example.yaml` to `secrets.yaml`, fill it in and flash with [ESPHome](https://esphome.io) 2026.12 or later.
3. Check the screen, touch, Wi-Fi and sensors.
4. Unplug USB. Feed 12 V, limited to 0.5 A, between 12V and G on an RS485 plug, still with no mains, and listen to each relay.
5. Fit it in the box. After the electrician's checks, close the lid and plug in through the residual-current adapter, first with no loads, then one at a time.
6. After an hour with all lamps on, unplug it, open it and check that nothing is too hot to touch or discoloured.

## Controls

The screen shows the time, temperatures and state. − and + add or remove one lamp group, in the order 1, 4, 2, 3. Fit your first ten bulbs in groups 1 and 4. One button returns the lights to the schedule and one starts or stops the pump. The same controls and the settings are on a web page on your phone.

- If the air at the lamps passes 45 °C, all lamps turn off and the box beeps. They stay off until you turn them on.
- With the SHT30 probe, one lamp group turns off above 30 °C and returns 2 °C lower. You can change the limit.
- With the same probe, the humidifier runs only while the lamps are on, because condensation on the sockets is most likely in the dark.

### Salinity and pH measured by hand

On the controller's web page, `http://grow-controller.local`, fill in **Measured EC**, **Measured pH** or both, and press **Save reading**. The controller adds the date and time. The last reading also shows on the screen.

- All readings are at `http://grow-controller.local/readings`, with a download for a spreadsheet.
- It keeps the last 200, through power cuts and updates. Download them now and then, because a broken or fully erased module loses them.
- **Delete last reading** removes a typing mistake.
- EC is in mS/cm. If your meter shows µS/cm, divide by 1000.
- It needs the right time, which comes from the internet after each start. Until then it refuses to save and says so.

## What was checked

- KiCad electrical rules: no errors or warnings.
- KiCad board rules: no errors, no open connections, and board and schematic agree. Of the 25 warnings, 24 are printed outlines that reach past the board edge and one is a harmless 0.1 mm track end.
- The 8 mm mains rule: raising it to 12 mm produced errors, so the rule is active.
- Every footprint was fitted to JLCPCB's own. The largest pad difference is 0.3 mm.
- The firmware compiles with ESPHome 2026.12.3, both as supplied and with every sensor file enabled. It fills about 31% of its space. The log of hand readings passed a test on a computer.
- **Not checked:** anything on real hardware, heat inside the box, radio range, electrical noise and insulation strength. It has no CE assessment. It is a one-off for your own use.

To change the design, edit `src/parts.py` and `src/layout.py`, then run `build.sh`. The schematic pages are laid out in `src/make_schematic.py`, which stops if a wire does not match `parts.py`.
