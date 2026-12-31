# Continuing the strawberry project

Read README.md and HANDOFF.md before changes. The owner requested SolidCraft via MCP without controlling the desktop. Use the headless MCP workflow in src/design.py. Keep work local unless asked to publish.

- Preserve v4 and v5 as released. Use a new revision directory for changed outputs. The generator is the reproducible source. Native edits need corresponding source changes to survive regeneration.
- Keep the short right turn, opposing slopes, covered water, gravity laps and removable plant holders. Preserve the open space under widely spaced sites and shallow starter pair. Explain any proposed departures to the owner.
- Site positions are repeated in the sites list, deck run calls, shade geometry and PDF labels. Change them together. The PDF has hand-placed numbers and the packaging text includes v5 filenames and upgrade advice. Update those when revising geometry.
- Check slopes and lap clearances separately from body interference. Review all export warnings. Regenerate in a clean directory, reopen the model, check compute errors, closed bodies, interference and unchecked pairs, then run src/check.py, src/flow.py and src/walls.py. Update expected counts and bed limits if the design changes.
- Record assumptions and actual measurements separately. A clean CAD inspection does not establish flow, dissolved oxygen, light exclusion, leak resistance or printability.
