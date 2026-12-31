# Engineering handoff • v4

## Intent and revision history

The goal is year-round strawberries such as Mara des Bois under controlled lighting, humidity and temperature. The owner wants a flowing nutrient film with no dedicated aerator or dependence on a Kratky air gap. Water must reach short roots and stay shielded from light. The design prioritizes low plastic use, few parts, a 500 × 500 mm FDM bed and tool-free repositioning.

Earlier designs used many separate parts, screws and seals. V3 consolidated these into gravity overlaps and integrated feed channels. V4 moved the spare site from the deep rear row to the shallow front left. For a v3 upgrade only the Turn deck, Turn shade, Drop deck and Drop shade change. Earlier files were unavailable during this handoff. The six sockets are fixed. Baskets lift and swap between sockets. Continuous sliding and isolated root compartments are still outside this design.

## Water path

1. A single pump from a lower vented reservoir feeds the rear left through the Ø12 inlet in the Source shade. The 16-wide supply groove falls 1% along the rear run, crosses the short right connector and returns along the front. Removable keyed shades cover the grooves.
2. Side taps aim a small dribble at each basket below the crown. The intended bulk flow continues to the front-left drop. All six taps remain present with the spare blank installed.
3. The lower film runs the opposite way at 2% on the straight sections. From front left it flows right, crosses the short stepped turn, then travels left through the rear roots to the Ø22 drain. The lower laps and upper drops are directional. They rely on open drainage and cannot hold pressure or backed-up water.
4. The return falls into the reservoir for air exchange. Pump, hoses, splash management, tank, cabinet controls and lighting are external to this model. Flow rate, lift, reservoir size and oxygen transfer remain undetermined.

## Geometry in mm

Assembly bounds including the inserts are X 16–814, Y 21–369, Z −15–163. The footprint is 798 × 348 and the height is 178. Allow additional room for plumbing, canopy, lights and service. Final X runs from cabinet left and Y from the front. Before the final rotation the generator uses (depth from rear, distance from left, elevation). The final transform maps (a,s,z) to (s,390−a,z).

| Basket | Zone | X | Y | Deck Z | Basket underside to floor |
|---|---|---:|---:|---:|---:|
| 1 | Rear left | 105 | 300 | 142.5 | 102.80 |
| 2 | Rear middle | 355 | 300 | 142.5 | 97.80 |
| 3 | Rear right | 704 | 300 | 119 | 59.32 |
| 4 | Front right | 572 | 90 | 119 | 49.64 |
| 5 | Starter | 280 | 90 | 100 | 16.72 |
| 6 | Spare starter, blank | 160 | 90 | 100 | 14.32 |

Clearance at the centre equals deck Z minus 38 minus F(i,X). In design.py the floor indices for baskets 1–6 are 0, 0, 1, 2, 3, 3. Clearance describes free height before roots grow. The rear pitches are 250 and 349. The nursery pitch is 120. Verify canopy spacing and root spread as plants mature.

The named CAD parameters are DrainBore 22, InletBore 12, TapWidth 2.4, BasketHole 52 and BasketBore 45. Related tap, taper, rim and port dimensions are also hard-coded. Review connected faces after changing a parameter.

## Build and assembly

19 printed pieces comprise three trays, four saddles, three decks, three shades and six baskets. Supply five split soft collars and one blank separately. The four plates have 4, 4, 7 and 4 parts respectively. Maximum print height is approximately 143 on plate 2. Check slicer margins, supports, bridging and warping. Preserve orientations, especially the corrected slopes of the left trays and the saddles printed on their sides. Choose opaque material and confirm actual light blocking.

1. Place saddles 1–4 with centres at X 52, 393, 495 and 765 on a level base. The taller supports of the left pair face front. Provide drain clearance underneath.
2. Seat the rear Drain tray first. Nest the Root turn over it, then the front Upper root tray over the turn. Check the 24 mm overlap zones. Keep discharge edges unobstructed.
3. Install the front Drop deck and shade, then Turn deck and shade, then rear Source deck and shade. Check that the discharge openings line up with the windows below. Inlet centre is (32,256) and drain centre is (36,300) in final XY.
4. Fit baskets with their 7-wide side ports facing the feed and small rim notches facing away. The Ø50 barrel sits in a Ø52 opening with a Ø64 flared rim. Overall basket height is 52.6. Twelve 5.4 × 21 side slots and five floor slots release roots. The internal throat is Ø22.
5. Fit soft Ø45.2 × 12 inserts with Ø16 centre holes for plants. Fully slit the real collars radially for installation. The CAD slit stops short of the top surface. Keep crowns above the wet zone and cover the spare with the solid disc.

## Evidence and next experiments

The headless rebuild reopened with 186 features, zero compute errors, 25 closed solids including inserts, zero interfering pairs and zero unchecked pairs. SolidCraft reported narrow triangles on Turn deck during 3MF export. The original script truncates the warning list. Remove the output slice on the export call for full diagnostics. The mesh checks confirm enclosed volumes and plate fit. Inspect the Turn deck in the slicer before printing.

1. First print one basket and a short deck and shade section cut from the design. Verify insertion, the nominal 0.6 gap from lip to rim and vertical alignment of the feed sill at deck +6.6 with port bottom at +5.9. Measure dribble delivery to short roots and check for crown wetting and stray light.
2. In secondary containment, run clean water through the whole assembly. Record pump head and flow, delivery at each tap, bulk flow at the drop, film depth and wetting at both overlaps. Check for pooling, splash, leakage, blocked outlets, pump stops, restart and reservoir drain-back capacity.
3. Measure dissolved oxygen and temperature at supply and return under representative conditions. Verify oxygenation before relying on passive aeration. Track root intrusion and whether mature baskets can still be removed without damaging shared roots.
