"""Write controller.kicad_pro with the board rules (JLCPCB four-layer limits, with margin)."""
import json, sys
rules = dict(min_clearance=.11, min_track_width=.2, min_via_diameter=.5, min_via_annular_width=.13, min_through_hole_diameter=.2, min_hole_to_hole=.25,
             min_hole_clearance=.2, min_copper_edge_clearance=.3, min_connection=.0, min_text_height=.55, min_text_thickness=.08, solder_mask_to_copper_clearance=0.0,
             min_silk_clearance=0.0, max_error=.005, use_height_for_length_calcs=True, min_groove_width=0.0, min_microvia_diameter=.2, min_microvia_drill=.1, min_resolved_spokes=1)
cls = dict(name="Default", clearance=.11, track_width=.2, via_diameter=.6, via_drill=.3, microvia_diameter=.3, microvia_drill=.1, diff_pair_gap=.2, diff_pair_width=.2,
           diff_pair_via_gap=.25, bus_width=12, wire_width=6, line_style=0, pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)", priority=2147483647)
json.dump({"board": {"design_settings": {"rules": rules, "rule_severities": {"silk_over_copper": "ignore", "silk_overlap": "ignore", "lib_footprint_mismatch": "ignore"}}},
           "meta": {"filename": "controller.kicad_pro", "version": 3}, "net_settings": {"classes": [cls], "meta": {"version": 4}},
           "sheets": [], "text_variables": {}}, open(sys.argv[1], "w"), indent=2)
