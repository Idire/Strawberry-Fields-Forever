"""Write controller.kicad_pro and controller.kicad_dru: JLCPCB four-layer limits, with margin, and the mains distances."""
import json, sys
rules = dict(min_clearance=.11, min_track_width=.2, min_via_diameter=.5, min_via_annular_width=.13, min_through_hole_diameter=.2, min_hole_to_hole=.25,
             min_hole_clearance=.2, min_copper_edge_clearance=.3, min_connection=.0, min_text_height=.55, min_text_thickness=.08, solder_mask_to_copper_clearance=0.0,
             min_silk_clearance=0.0, max_error=.005, use_height_for_length_calcs=True, min_groove_width=0.0, min_microvia_diameter=.2, min_microvia_drill=.1, min_resolved_spokes=1)
cls = dict(name="Default", clearance=.11, track_width=.2, via_diameter=.6, via_drill=.3, microvia_diameter=.3, microvia_drill=.1, diff_pair_gap=.2, diff_pair_width=.2,
           diff_pair_via_gap=.25, bus_width=12, wire_width=6, line_style=0, pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)", priority=2147483647)
mains = dict(cls, name="Mains", clearance=2.9, track_width=2.0, priority=0)
json.dump({"board": {"design_settings": {"rules": rules, "rule_severities": {"silk_over_copper": "ignore", "silk_overlap": "ignore", "lib_footprint_mismatch": "ignore"}}},
           "meta": {"filename": "controller.kicad_pro", "version": 3}, "net_settings": {"classes": [cls, mains], "netclass_patterns": [{"netclass": "Mains", "pattern": "/M_*"}], "meta": {"version": 4}},
           "sheets": [], "text_variables": {}}, open(sys.argv[1], "w"), indent=2)

open(sys.argv[1].replace(".kicad_pro", ".kicad_dru"), "w").write("""(version 1)
# 230 V, reinforced insulation. 8 mm covers IEC 62368-1 even for pollution degree 3 and the weakest board material (2 x 4.0 mm).
(rule "mains to low voltage, through air" (constraint clearance (min 8mm)) (condition "A.NetClass == 'Mains' && B.NetClass != 'Mains'"))
(rule "mains to low voltage, along the surface" (constraint creepage (min 8mm)) (condition "A.NetClass == 'Mains' && B.NetClass != 'Mains'"))
# live to neutral, and across an open relay: basic insulation is 2.5 mm
(rule "between mains nets" (constraint clearance (min 2.9mm)) (condition "A.NetClass == 'Mains' && B.NetClass == 'Mains' && A.NetName != B.NetName"))
""")
