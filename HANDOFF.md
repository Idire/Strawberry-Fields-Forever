# Engineering handoff • v5

## Intent and revision history

The goal is year-round strawberries such as Mara des Bois under controlled lighting, humidity and temperature. The owner wants a flowing nutrient film with no dedicated aerator or dependence on a Kratky air gap. Water must reach short roots and stay shielded from light. The design prioritizes low plastic use, few parts, a 500 × 500 mm FDM bed and tool-free repositioning.

Earlier designs used many separate parts, screws and seals. V3 consolidated these into gravity overlaps and integrated feed channels. V4 moved the spare site to the shallow front left. V5 fixes the water path after a design review, as listed below. The six sockets are fixed. Baskets lift and swap between sockets. Continuous sliding and isolated root compartments are still outside this design.

| Problem in v4 | Change in v5 |
|---|---|
| One unguarded drain, spill after about 0.4 L if blocked | Slotted root guard, second guarded hole as an overflow 5.6 above the drain lip and 7.5 below the spill wall |
| Outlet sills 0.6 to 5.0 below the supply floor | Every sill about 0.5 above the local supply floor |
| Feed port partly behind the foam, 2.6 open | Port 4.0 high, fully below the foam seat with a 1.6 roof |
| Dribbles could run off the deck | 2.5 high ring around each socket, with two notches back into the root channel |
| 1.0 gap under the rear lap, 1.65 at the front lap | 3.5 and 3.05, with a drip groove under each upper part |
| Decks rested loose | Two posts on the tray walls engage slots in each deck |
| Ø22 rigid neck | Ø36 neck. A 12-wide roofed spout reaches in to radius 12, leaving 30 clear on that axis |
| Turn and drop supply grooves only 4.1 and 4.2 deep at their start | 5.6 and 4.9 deep |
| 0.2 wall between the supply groove and each outlet landing, which slicers drop | 1.6 wall. No wall in any part is under 1.2, two lines of a 0.6 nozzle |

Hollowing the Root turn was tried and dropped. At 15% infill it saved about 45 g of 1 kg, added print time and put long bridges under a watertight floor.

## Water path

1. A single pump in the tank on the shelf below feeds the rear left through the Ø12 inlet in the Source shade. Set it to 1.0 L/min, 1.2 at most. The 15.2-wide supply groove falls 1% along the rear run, crosses the short right connector and returns along the front. Removable keyed shades cover the grooves.
2. Side taps aim a small dribble at each basket below the crown. At 1.0 L/min the estimate is 51 to 80 mL/min per tap and 610 mL/min of bulk flow at the front-left drop. This comes from a hand calculation in src/flow.py, not a test. All six taps remain present with the spare blank installed.
3. The lower film runs the opposite way at 2% on the straight sections. From front left it flows right, crosses the short stepped turn, then travels left through the rear roots to the Ø22 drain. If the drain guard clogs, the water rises 5.6 and leaves through the overflow. The lower laps and upper drops are directional. They rely on open drainage and cannot hold pressure or backed-up water.
4. Both tails empty into the enclosure's chute and fall into the tank on the shelf below, which is the only planned oxygenation. Oxygen transfer is unmeasured. The tank, pump, chute, floor tray, lighting and controls belong to the enclosure and electronics work.

## Geometry in mm

Assembly bounds including inserts and tails are X 16–814, Y 21–369, Z −51–166. The saddle base is Z −19, so the planter stands about 185 high and the tails hang 32 below its base. Keep X 12–68, Y 252–348 clear of saddles for the chute, and an 18 circle at (36,212) clear from base to feed for the supply hose. Final X runs from cabinet left and Y from the front. Before the final rotation the generator uses (depth from rear, distance from left, elevation). The final transform maps (a,s,z) to (s,390−a,z).

| Basket | Zone | X | Y | Deck Z | Basket underside to floor |
|---|---|---:|---:|---:|---:|
| 1 | Rear left | 105 | 300 | 142.5 | 106.80 |
| 2 | Rear middle | 355 | 300 | 142.5 | 101.80 |
| 3 | Rear right | 704 | 300 | 119 | 59.32 |
| 4 | Front right | 572 | 90 | 119 | 51.64 |
| 5 | Starter | 280 | 90 | 100 | 16.72 |
| 6 | Spare starter, blank | 160 | 90 | 100 | 14.32 |

Clearance at the centre equals deck Z minus 38 minus F(i,X). In design.py the floor indices for baskets 1–6 are 0, 0, 1, 2, 3, 3. Clearance describes free height before roots grow. The rear pitches are 250 and 349. The nursery pitch is 120. Verify canopy spacing and root spread as plants mature.

The named CAD parameters are DrainBore 22 (tails), InletBore 12, TapWidth 2.4, BasketHole 52 and BasketBore 45. Related tap, taper, rim and port dimensions are also hard-coded. Review connected faces after changing a parameter.

## Build and assembly

23 printed pieces comprise three trays, four saddles, three decks, three shades, six baskets, two drain tails and two root guards. Supply five split soft collars and one blank separately. The four plates have 4, 4, 11 and 4 parts respectively. Maximum print height is approximately 148 on plate 2. PrusaSlicer at 0.2 layers, 3 walls and 15% infill gives about 2.9 kg of PETG and 222 hours with default speeds and a 0.4 nozzle, without supports. A 0.6 nozzle with 0.3 layers and 2 walls gives about 3.2 kg and 125 hours. It flags the Root turn as having a thin fragile part. Check slicer margins, bridging and warping. Preserve orientations, especially the corrected slopes of the left trays, the saddles on their sides and the guards and tails upside down. Choose opaque material and confirm actual light blocking.

1. Place saddles 1–4 with centres at X 76, 393, 495 and 765 on a level base. The taller supports of the left pair face front. 
2. Seat the rear Drain tray first. Drop a tail into each hole at (40,321) and (40,279), then a guard over each. The hole at Y 279 is the overflow. Nest the Root turn over it, then the front Upper root tray over the turn. Check the 24 mm overlap zones. Keep discharge edges unobstructed.
3. Install the front Drop deck and shade, then Turn deck and shade, then rear Source deck and shade. Check that the discharge openings line up with the windows below. Lower each deck over its two locating posts. Inlet centre is (32,256) in final XY.
4. Fit baskets with their 7-wide side ports facing the feed and small rim notches facing away. The Ø50 barrel sits in a Ø52 opening with a Ø64 flared rim. Overall basket height is 55.6. Twelve 5.4 × 21 side slots and five floor slots release roots. The internal neck is Ø36.
5. Fit soft Ø45.2 × 12 inserts with Ø16 centre holes for young plants, and cut wider ones as crowns grow. Fully slit the real collars radially for installation. The CAD slit stops short of the top surface. Keep crowns above the wet zone and cover the spare with the solid disc.

## Evidence and next experiments

The headless rebuild reopened with 258 features, zero compute errors, 29 closed solids including inserts, zero interfering pairs and zero unchecked pairs. SolidCraft reports narrow triangles on the three decks during 3MF export. The mesh checks confirm enclosed volumes and plate fit. src/walls.py finds no wall under 1.2. src/flow.py measures the slopes, sills, lap gaps, overflow levels and post engagement in the table above. Inspect the Turn deck in the slicer before printing.

1. First print v5/Test/Test-plate.3mf, about 90 g. It is socket 6 with its basket, groove and shade, cut from the model by src/testpiece.py. Fit a foam collar, rest the deck level over a tub at least 60 deep and pour water into the closed end of the groove. At 665 mL/min, the flow estimated to reach this socket in the full planter, expect about 50 mL/min through the basket. Verify insertion, the nominal 0.6 gap from lip to rim, that the collar stays dry, that no water runs outside the ring, and stray light.
2. In secondary containment, run clean water through the whole assembly. Record pump head and flow, delivery at each tap, bulk flow at the drop, film depth and wetting at both overlaps. Block the main drain guard and confirm that the overflow carries the full flow without a spill. Check for pooling, splash, leakage, blocked outlets, pump stops, restart and reservoir drain-back capacity.
3. Measure dissolved oxygen and temperature at supply and return under representative conditions. Verify oxygenation before relying on passive aeration. Track root intrusion and whether mature baskets can still be removed without damaging shared roots.
