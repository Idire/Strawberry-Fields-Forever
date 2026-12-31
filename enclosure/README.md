# BROR grow enclosure, revision 1

A chamber of 3 mm aluminium sandwich panel on one shelf of an IKEA BROR (85 × 40 cm), with the tank and pump on the shelf below. **Digital design only.** Nothing has been cut, wired or grown in.

| Closed | Door, fascia, tank lid and front posts hidden |
|---|---|
| ![Closed](closed.png) | ![Open](open.png) |

> **Two parts are not ready to cut: the lamp tray and the tank lid.** They wait for the holder screws and the tank, and their drawings are marked. The other 12 panels use measured sizes, IKEA's BROR models and the chosen bulb. Fold a test strip before cutting any of them. When a size is measured, remove its part from `PENDING` in `src/panels.py`.

## Measure before ordering

Type these into the block at the top of `src/panels.py`, then rerun the two scripts under Checks. Every part, drawing and nested sheet follows. If a size cannot work, the script stops and says why.

| Name | Estimate | What to measure | Basis | It changes |
|---|---:|---|---|---|
| `HOOK` | 200 | Hook spacing up the BROR post | **IKEA 3D model** | Box height, chute length |
| `POST` | 43 | Width of a front post, seen from the front | **IKEA 3D model**, 40 leg plus hook bosses | Door, fascia, front frame, lamp tray |
| `SOCKET_D` | 60 | Lamp holder base diameter | **Measured by the owner** | Lamp spacing check |
| `SOCKET_H` | 50 | Lamp holder height | **Measured by the owner** | Height of the bulbs |
| `SCREW_PITCH` | 40 | Between the holder's two screw holes | Listing photo, scaled to 60 mm | Lamp tray slots, which allow ±8 |
| `SCREW_D` | 4.3 | Slot width for the holder's screws | Guess for an M4 screw | Lamp tray slots |
| `BULB_L` | 110 | LED bulb length | IKEA listing | Height of the bulbs |
| `TANK_W`, `TANK_D`, `TANK_H` | 380, 290, 315 | Outside of the tank, at the rim | Shop listing | Tank lid, chute length |

The owner confirmed that the lamp holders are valid. The screw spacing and screw size are still to be measured.

### BROR sizes

Measured on 31 December 2026 from the 3D viewer on IKEA's pages for the 190 cm post (103.332.87) and the 84 × 39 cm shelf (803.332.84). The models are IKEA's and are not stored here.

| Feature | Size |
|---|---|
| Post | angle, about 40 mm legs, 42.7 mm over the hook bosses, 1900 mm high |
| Hook rows | ten, every 200 mm |
| Hook tips | under 6 mm in from the outside of the post, so the box clears them by about 3 mm |
| Shelf | 842.6 × 391.4 mm, 51.6 mm deep at the edge, flat top |
| Under the shelf | one crossbar at mid-width, X 415 to 424. Nothing crosses the drain or hose openings |

With 800 mm between shelves the chamber has 748 mm clear, and with 600 mm below it the tank has 548 mm. With four shelves, use hook rows 1 (tank), 4 (chamber), 8 (above the chamber) and 10 (top), counted from the floor. The shelf is rated 95 kg. IKEA asks for at least four shelves in a 190 cm section, and wall anchoring.

## Layout

- **Floor tray** (30 mm lips) is the lowest and outermost part. Walls stand inside it, so condensation and spills run into the tray and down the oval drain chute to the tank. If the planter drain blocks, its water follows the same route.
- **Chamber:** 819 × 368 mm inside, with plants and lamps sharing the same air. There is about 365 mm between the top of the planter and the bulbs. Keep leaves at least 50 mm below them.
- **Lamps:** 20 positions on a tray that slides out of the front once the fascia is loosened. Bulbs can be changed through the door. The owner chose to leave out the clear window and lamp fan of earlier drawings, so that the lamps warm the plants by day.
- **Mixing fan:** a 120 mm 12 V fan inside the right wall, level with the bulbs, on 20 mm spacers. It blows left across the bulbs and runs all the time from the controller's MIX plug. It keeps the sockets drier and stops hot air collecting at the top.
- **Front rail and fascia:** the rail ties the front together and the door seals against it. The fascia hides the bulbs. Its bottom lip rests on the rail, on a 3 mm foam strip at the front edge, so condensation runs back into the chamber.
- **Door:** one folded leaf. Use lift-off hinges on the left, magnetic catches on the right, and foam seal (3 mm on the side frames, 6 mm on the front rail). Its long bottom fold drips into the floor tray. Plug the small corner notches with foam.
- **Return:** both planter tails (X 40, Y 279 and 321) empty into the printed chute. Water then falls about 37 cm to a 200 mm deep reservoir. The chute stops above the tank rim, so the tank slides out forward once the hose is disconnected.
- **Tank:** [BAMBOX 24 L black polypropylene box](https://www.leroymerlin.es/productos/caja-de-almacenaje-con-tapa-bambox-material-reciclado-alta-resistencia-negro-31-5x29x38-cm-24l-82157007.html) from Leroy Merlin, €12.99 when checked. The listing swaps width and height in one place, so measure it. Filled 200 mm deep it holds roughly 14 L, with about 9 L spare for water draining back. It is a storage box, not sold for food or liquids: fill it and leave it a day before use. The milled lid replaces its own lid and has a 60 mm filling hole, a 40 mm hole for the pump plug and return hose, and three 16 mm probe holes.
- **Controller:** one closed plastic box, 300 wide × 220 high × 120 mm deep, standing in the middle of the shelf above with its lid and screen facing forward. It replaces the 12 V supply, relays and separate mains box of revision 1. Fix it to the shelf so that a pulled cable cannot tip it. Keep about 120 mm free on its left for plugs and 60 mm on its right. See [the controller guide](../controller/README.md).
- **Cables:** mains uses the left side of the box, 12 V and sensors the right, and nothing enters from below. Keep the same split behind the enclosure, with grommets in all three 20 mm holes and a drip loop in every cable:
  - Lamp cable: rear left hole (X 45), then up behind the tray to the joints above it.
  - Fans, thermostat and lamp temperature probe: upper rear right hole (X 795).
  - Chamber sensors: lower rear right hole (X 795).
  - Pump and humidifier: up the back to their sockets on the left of the box. Each run is about 2 m, so measure both cables. Extend them only from the dry side, never under water.

| Side opening | Position (Y, Z) | Use |
|---|---|---|
| Four Ø4.3, right | 195, 612 | Mixing fan screws |
| Ø152, right | 195, 419 | Cold air in, covered until fitted |
| Ø152, left | 195, 275 | Air back to the air conditioner, covered until fitted |
| Ø50, right | 95, 260 | Humidifier mist, humidifier stands on the tank shelf |
| Ø38, left | 195, 612 | Fresh air fan, blowing out the warmest and dampest air |
| Ø38, right | 290, 260 | Filtered inlet |

## Lamps

The holders are white surface-mount E27, 20 pieces, screwed to the underside of the lamp tray with the bulbs pointing down. Bulbs are 230 V.

Four groups of five, spread so that each group covers the whole bed. Group = (2 × column + row) mod 4 + 1, counting columns from the left and rows from the front, both from 0. Limit: 10 W per bulb, 50 W per group.

**Bulb:** [IKEA SOLHETTA E27, 806 lm, 5 W, 4000 K](https://www.ikea.com/es/es/p/solhetta-bombilla-led-e27-806-lumenes-globo-blanco-opalo-10591511/), article 105.915.11, 60 mm wide, colour rendering index 90, rated 25,000 hours. It was €3.49 for two on 31 December 2026, a price valid until 30 April 2027, and €4.99 before. It is not dimmable, which the four groups replace. IKEA's page does not say if it suits damp places. Here it sits in damp air, so expect some to fail early and keep spares.

Estimates, assuming 14.5 µmol/s per 1000 lm and 60% of the light reaching the bed (±30%):

| Groups on | Bulbs | Power | Light at the bed | Bulb cost |
|---|---:|---:|---:|---:|
| 2 | 10 | 50 W | about 230 µmol/m²/s | €17.45 |
| 3 | 15 | 75 W | about 345 | €27.92 (16 bulbs) |
| 4 | 20 | 100 W | about 460 | €34.90 |

**Put the first ten bulbs in groups 1 and 4.** The controller turns groups on in the order 1, 4, 2, 3, two by default, so bulbs in 2 and 3 alone would stay dark. Seen from the front, groups 1 and 4 are:

- Columns 1, 3 and 5: the front and rear sockets.
- Columns 2 and 4: the two middle sockets.

In a simple light model this keeps all six plant positions within about 7% of the average.

Cost of about 8,000 lm for 16 hours a day, with electricity assumed at €0.17 per kWh:

| Bulb | Needed | Buy | Power | Electricity per year |
|---|---:|---:|---:|---:|
| **IKEA SOLHETTA 806 lm, 5 W** | 10 | €17.45 | 50 W | about €50 |
| IKEA SOLHETTA 1521 lm, 9.5 W, 2700 K | 6 | €41.94 | 57 W | about €57 |
| Lexman 1521 lm, 10.5 W (Leroy Merlin, three for €15.99) | 6 | €31.98 | 63 W | about €63 |
| Lexman 1521 lm, 7.2 W, class A (three for €17.99) | 6 | €35.98 | 43 W | about €43 |

The class A bulb would take more than two years to repay its higher price, and six bulbs light the bed less evenly.

To check the real light, a phone light meter should read about 14,000 lux at leaf height for 200 µmol/m²/s from a white bulb. Phones are only roughly accurate.

In a [study of 'Albion'](https://pmc.ncbi.nlm.nih.gov/articles/PMC9965992/), 16 hours of light gave far more fruit than 12, and raising the light from 200 to 450 made little difference. Start with 10 bulbs for 16 hours, measure, then add groups if needed. Mara des Bois may respond differently.

## Heat and air

- The panel barely insulates (U about 5.6 W/m²K). With the small fresh air fan running, the chamber loses or gains about 15 W per °C. All lamp power now ends up as heat in it.

| Groups on | Lamp heat | Chamber above the room, estimated |
|---|---:|---:|
| 2 | 50 W | 3 to 4 °C |
| 3 | 75 W | 5 to 6 °C |
| 4 | 100 W | 7 to 8 °C |

- **The setup will stand in a basement that the owner says is not too hot in summer.** Its temperature has not been measured. With two groups on:

| Basement | Lights on | Lights off | What it means |
|---:|---:|---:|---|
| 12 °C | 15 to 16 °C | about 12 °C | Slow growth. Add a third group before buying a heater |
| 16 °C | 19 to 20 °C | about 16 °C | Good |
| 20 °C | 23 to 24 °C | about 20 °C | Good, nights a little warm |
| 24 °C | 27 to 28 °C | about 24 °C | Warm. Keep to two groups |
| 27 °C | 30 to 31 °C | about 27 °C | Too warm for good fruit set. Cool it, or use one group |

- Put a cheap minimum and maximum thermometer in the basement now. **Do not buy the air conditioner until it shows a need.** A portable one also needs somewhere outside the basement to blow its hot air.
- Basements are often damp. Measure humidity too, because the humidifier may not be needed. When the lamps go off the air cools by 3 to 4 °C, which turns 70% humidity into almost 90%. If the basement itself is above about 75%, a small dehumidifier in the room protects the sockets better than anything inside the box.
- Holding 21 °C in a 30 °C room needs about 135 W of cooling in the dark and 185 W with two groups on. A portable unit gives about 2000 W. Do not connect its full airflow. Take a share of its cold air through a small fan or damper, and leave its own thermostat running it. Try the chamber without it first.
- Foam sheet (10 mm closed cell) on the outside of the walls is the cheapest improvement if cooling or winter condensation becomes a problem.
- Plants in a sealed chamber use up the CO2 quickly. The 40 mm fan should give about 5 m³/h whenever the lamps are on. It also removes moisture, so it is still needed.
- **Condensation** forms mostly after the lamps go off, when the air cools. Four cheap measures keep it off the sockets:
  - Run the mixing fan day and night.
  - Line the underside of the top cap with 10 mm self-extinguishing closed-cell foam. It is the cold surface right above the lamp joints.
  - Keep the humidifier off in the dark, and aim for 65 to 75% humidity by day.
  - Use low-mineral water in an ultrasonic humidifier, or use an evaporative one. Hard tap water leaves a mineral film that can conduct when damp. Point the mist at the plants, never up.

## Water

- Pump: the owner's choice is a JN-500, 10 W, EU plug, listed at 600 L/h and 1.25 m maximum head. At 0.6 to 0.8 m of lift, a straight line between those two figures gives about 3 to 5 L/min. If the real head is only 1.0 m, it gives 1.5 to 3.5 L/min. The planter wants 1.0 L/min, 1.2 at most, so the pump is strong enough and must be turned down.
- Setting the flow: fit a tee in the supply hose just above the tank lid, with a tap on its side branch. The branch goes back into the tank through the 40 mm hole, beside the pump cable, and adds some extra stirring. Fit a second tap on the hose to the planter. With that hose end over a jug at planter height, adjust the taps until 1 litre takes 60 seconds, never less than 50. Check again when the tank is low, and after cleaning. The controller can only switch this pump on and off.
- The drop is estimated to remove about 20% of the oxygen shortfall on each pass, or about half per hour at 1 L/min. That comes from a weir formula, not a test. Measure dissolved oxygen, and keep an air stone as a fallback.

## Electrical safety

This is a metal box next to water, and the lamp sockets now sit in damp air without being made for it. Have a qualified electrician check the mains side before it is powered.

1. Plug the controller into a 30 mA residual-current adapter at the wall. The pump and humidifier plug into the controller. The adapter is essential, not optional: test it every month. Mains is present in two places, the lamps and the pump. Everything else in the chamber and planter is 12 V or less. Use the pump only with a drip loop in its cable, and its cable and plug undamaged. Unplug it before putting a hand in the tank.
2. Keep the lamp wiring dry and closed.
   - Make every joint above the lamp tray in a sealed box (IP65) or gel-filled connector, at most 40 mm high, with strain relief.
   - The holders' backs are open in the listing's style of base. Put a 1 mm insulating disc between each holder and the metal tray, grommet the cable hole, keep the screw tips clear of the wiring, and seal around the base with neutral-cure silicone.
   - Fit a bulb or a blanking cap in every powered socket. Do not connect a group that has empty, open sockets.
   - Do not use a holder that has no voltage marking.
   - Never spray plants with the lamps powered.
   - Look for rust, green deposits or brown marks in the sockets every month at first.
3. Earth every metal panel and the BROR frame, including the lamp tray above the plants, with a separate bonding wire to the earth bolt on the left side of the controller box. The earth core of the lamp cable goes to the lamp tray. The panel's two skins are insulated from each other by the plastic core, so each earth bolt needs toothed washers biting into both. Do not rely on rivets, hinges or painted joints. Use flexible earth leads to the door and lamp tray, and test continuity.
4. Unplug the controller at the wall before changing a bulb, wiping near the lamps or removing the fascia.
5. Protect against overheating twice. The chamber should stay far below these limits, so they only act on a fault. Both are still worth fitting.
   - First, a normally closed thermostat of about 50 °C on the controller's LAMP CUTOUT plug, mounted under the lamp tray. It drops all four lamp relays.
   - Second, a one-shot 250 V thermal fuse of about 72 to 77 °C in **each of the four lamp lives**, above the lamp tray and before the first holder. Crimp them, because soldering can trip them, and sleeve them. One fuse in a single live would leave the other groups on. Put them in the sealed joint box.
   - The temperatures are a design choice, not tested.
6. Ordinary sandwich panel has a combustible polyethylene core. Ask for a fire-retardant (FR) core.
7. The lamp cable is seven-core flexible, 1 mm²: four lives, one neutral, one earth, one unused. Insulate both ends of the unused core. The controller's 4 A slow main fuse protects it.
8. Cables entering from below or behind need a drip loop. Rubber grommet and seal every hole.

**What remains.** Moisture can still get into the sockets and corrode them, or leak current to the earthed metal. If that happens, the residual-current device cuts everything, **including the pump**, and roots in a thin film dry out within hours. Check the screen daily. If it trips repeatedly, replace the holders with sealed E27 ones (IP65 with a rubber skirt), which fixes this without a window. No water or insulation test has been done.

## Cutting and folding

- [Panels.pdf](Panels.pdf) shows every part. [dxf](dxf) has one file per part and two nested layouts: one 3050 × 1500 sheet, or two 2440 × 1220 sheets. 14 panels, 3.2 m², about 12.2 kg.
- Layers: `CUT` outline, `HOLES`, `V_GROOVE_90` groove centre lines, `TEXT` not cut. All parts are drawn from the groove face, which becomes the inside.
- V-groove: 90° cutter with a flat tip of about 2 mm, leaving the outer skin plus about 0.3 mm of core. All folds are 90°.
- Fold lines sit at the outside size. **Fold a 100 mm test strip first** and compare its outside size with the drawing, because the exact allowance depends on the cutter and panel.
- The lamp tray has a 12 mm cable hole and two screw slots per holder. Positions elsewhere in these notes are for the estimated sizes.
- Rivet holes (4.2 mm) are in one part of each pair. Drill through into the other at assembly, then seal.
- Shelf: use `dxf/shelf-drilling-template.dxf`. Drill two 44 mm holes 42 mm apart, saw out the points between them, and drill one 25 mm hole. Paint and edge-trim the cuts.

## Assembly order

1. Drill the chamber shelf. Leave the shelf above off.
2. Set the floor tray, seal its corners, then seal the chute flange and hose grommet.
3. Rivet the walls to the back, then the lamp rails and the front rail. Seal the wall joints. Fit the mixing fan.
4. Place the planter part by part through the 710 mm opening.
5. Wire and earth the lamp tray, slide it in, fit the fascia with foam along its edges, then the foam-lined top cap and the upper shelf. Anchor the BROR to the wall.

## Checks

`src/panels.py` is the only place to edit dimensions. From the repository root, with `requirements.txt` plus `ezdxf rectpack matplotlib` installed:

```sh
python enclosure/src/flats.py enclosure
python enclosure/src/model.py enclosure v5/Strawberry-v5.step 22
```

The planter STEP is an input. The last number lifts it so its saddles stand on the floor tray: 22 for v5, 18 for v4. The pictures show v5.

- **v5** (`v5/Strawberry-v5.step`, commit 09d654a): no collisions, every pair checked, all solids closed.
- **v4** does not fit: its Saddle 1 hits the chute flange.
- Each panel's solid volume matches its flat pattern.

Two other sets of sizes were modelled with v5 before the window was removed, with no collisions: hooks 195, posts 48, holders 86 × 60 and a 220 mm tall tank; and hooks 205, posts 35, holders 70 × 40 and a 330 mm deep tank.

Fold strength, sealing, airflow, light level and temperatures have not been tested.
