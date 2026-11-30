# CHANGELOG.md (add under 1.1.0)
- Furniture picker (style dropdown, per-room checklist, quantities, chair type and arrangement) and presets Bedroom, Cafe and Retail shop.
- New helpers: bed, nightstand, dresser, wardrobe, counter, stool, bench, display_unit, chairs_around, bookcase_run, vent, wall_mat, floor_mat. `chair(kind=...)`, `art(kind=, frame=, image=)`.
- door() rebuilt: snaps to the wall, parallel, flush opening cut with a Boolean modifier, recessed leaf. art() snaps flat onto the wall.
- reserve(wall=True) so a door is no longer pushed 0.15 m off the wall; reserve(group=) for chairs and bookcase runs.
- Per-room looks: eleven wall finishes, five floor finishes, twelve palettes; Wall finish, Wall colour and Floor dropdowns defaulting to the preset.
- Bookcases fill with books on any facing.
- Light audit no longer treats a lamp fixture named like furniture (Desk_Lamp) as furniture that swallows its own light.
- Upload your own photos for the picture frames (resized in the browser, embedded in the full script, packed into the .blend, cropped to fit).
- Helper self-test covers the new finishes and picture patterns. Added tests/stub_test.py and tests/dom_test.js.
