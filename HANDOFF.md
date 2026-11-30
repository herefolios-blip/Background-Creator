# Handoff: status and next steps

Repo: https://github.com/herefolios-blip/Background-Creator
Briefing for AIs: `AI_CONTEXT.md`. Helper reference: `docs/HELPERS.md`. Source of truth: `index.html`.
Last updated 25 November 2026.

## Starter prompt for a new chat
> Read https://raw.githubusercontent.com/herefolios-blip/Background-Creator/main/AI_CONTEXT.md and https://raw.githubusercontent.com/herefolios-blip/Background-Creator/main/HANDOFF.md, then fetch https://raw.githubusercontent.com/herefolios-blip/Background-Creator/main/index.html. Continue from the "Next steps" list. I test everything in Blender myself and will send screenshots and the `build_log` text.

Give the full `index.html` URL in the message. Some chat AIs can only fetch links that appear verbatim in the message, and "the same folder" is not enough.

If the AI cannot browse, paste `AI_CONTEXT.md`, this file and `index.html`.

## What the project is
A single-page tool that writes prompts for chat AIs. The AI returns a Blender (bpy) script that builds a photoreal virtual-production backdrop (room set behind on-camera talent). Workflow: fill fields, send five stage prompts in one chat, paste each reply into the assembler, run the full script in Blender, tune with the Render tweaks script.

## Done and confirmed by the user's renders
- Staged build and assembler, scene reset, procedural materials with per-object variation, wood grain aligned to boards, plants with stems, book rows, framed pictures, collision-free placement, talent clear zone, auto exposure, photographic finish option, saved projects.
- Props visible in frame (the earlier "only a rug" problem is gone).
- No black wedges at the ceiling corners in the last five renders. The cause was dark vents, so prompt rule 25 now makes vents light and flush. `seal_gaps()` found nothing to patch.
- Stray glow from sconces beside bookcases is gone in the latest render. Two causes were fixed: bookcase shelves were being counted as light fixtures, and wall fixtures were placed where bookcases stand. The `Light audit` log line has not been seen yet, so confirm it on the next build.
- Furniture helpers: `sofa()` was confirmed as "no longer reads as boxes". `table()` (round), `bookcase()` and `desk()` have appeared in renders and look right.
- Shelf-visibility guard: plants, lamps and tables no longer stand in front of bookcases.

## Written and tested only without Blender
These pass the stubbed-`bpy` test (`tests/stub_test.py`) and the fake-DOM test (`tests/dom_test.js`). Neither shows how anything looks in Blender or in a real browser.
- **Furniture picker in the app:** a *Furniture style* dropdown and a *Furniture pieces* checklist with per-room defaults, a *Show all pieces* box, save and load of the ticks, and prompt rule 29 ("build exactly the pieces listed").
- **Presets:** Bedroom, Cafe and Retail shop, plus the new pieces offered (unticked) in Kitchen, Hotel lobby, Loft studio and a few others.
- **New helpers:** `bed()`, `nightstand()`, `dresser()`, `wardrobe()`, `counter()`, `stool()`, `bench()`, `display_unit()`, all in the three styles.
- **Light audit fix:** an object whose name contains both a fixture word and a furniture word (for example `Desk_Lamp`) no longer counts as furniture that swallows its own light.
- **Walls, doors and vents (from the first multi-preset renders):** `door()` and `vent()` snap to the wall, sit parallel to it and cut a flush opening with a Boolean modifier. `art()` snaps flat onto the wall. `reserve(..., wall=True)` stops a door being pushed off the wall.
- **Variety:** the app now has *Wall finish*, *Wall colour* and *Floor* dropdowns, each defaulting to "Match the preset" through a per-room look table (`LOOK` in `index.html`). Eleven procedural wall finishes, five floor finishes, twelve palettes, four picture patterns and five frame styles, and a *Furniture style* of "Match the preset".
- **Quantities and arrangement:** number boxes for chairs, bookcases, stools, nightstands, armchairs, tables, display units, plants and wall art. *Chair type* (meeting, task, dining) and *Chair arrangement* (around the table, row, scattered). New `chairs_around()`, `bookcase_run()` and `chair(kind=...)`. Library asks for five bookcases in one run, Boardroom for eight meeting chairs around one table.
- **Books on any bookcase:** `bookcase()` now fills shelves when facing along X too.
- **Photo upload for frames:** a file picker in *Look and lighting* (up to 6 photos, shrunk to 1024 px JPEG in the browser, kept in memory only and not saved with projects). *Build full script* embeds them as base64 after the helpers and the script packs them into the .blend as `photoN_<hash>` images with a fake user. The one-shot prompt needs the *Copy photos script* button run once in Blender first. Prompt rule 32 tells the AI to hang them with `art(..., image='NAME')`. `art()` crops each photo to its frame.
- **Helper self-test** now checks every wall and floor finish and picture pattern, so a node-name problem on a Blender version is reported in one click.

## Written but NOT yet confirmed in Blender (verify first)
1. Desk, sideboard and TV-unit extension of the shelf guard, and the order-independent bookcase check. The last render showed a desk covering the bottom shelf of a bookcase.
2. `chair()`, `sideboard()`, `tv_unit()`, `rug()` and `curtain()` visually. None has appeared in a render yet.
3. The `midcentury` and `industrial` styles. Only `modern` has been rendered.
4. The `fabric`, `carpet` and `leather` materials in `pbr()`. The weave is fine and may only be visible close up.
5. `door()`, `window_light()` and its pane-shaped shadow pattern, plaster stains and scuffs, art mounts and glass.
6. `Light audit`, `Hid wall fixtures that sat inside furniture` and `Moved lights onto their fixtures` log lines.
7. The fallback lighting, which only runs when stage 3 fails.
8. The eight new furniture helpers, the Bedroom, Cafe and Retail shop presets, and the furniture picker. Do a Bedroom build first (bed, nightstands, dresser, bench in one frame), then a Cafe (counter, stools, display unit). Check the bed's orientation (headboard against the wall), that nothing covers the display unit, and the `Layout` line for `NO ROOM`.
9. Whether the chat AI follows rule 29 and the picker's style. `plant()` and `art()` have no `style=` argument, so check it does not pass one.
10. **Run the helper self-test first.** The wall and floor finishes use Blender node and socket names (Brick, Wave, Checker, White Noise, Gradient) that have not been run in Blender. A `FAIL: wall and floor finishes` line names the finish. Then check each finish by eye: scale, colour, whether brick, slats and trellis read as real. Expect to tune them.
11. `door()` and `vent()` openings: the `Wall openings` log line, the door flush and parallel in the wall, no black gap beside the frame, no missing wall pieces from the Boolean. The cutter is hidden from render (`Cutter_<name>` in the `Cutters` collection).
12. `chairs_around()` with a boardroom table (every chair facing the table, tucked in, no chair inside the table), `bookcase_run()` (edge to edge, five cases, books on every shelf), and books on a bookcase facing X.
13. Picture patterns and frames (do the pictures now differ?), and uploaded photos: confirm each appears in a frame, the right way round (not mirrored), cropped not stretched, and that re-running the script does not duplicate images. The browser side (`FileReader` and canvas resize) is not covered by `tests/dom_test.js`.
For each: rebuild, then read the matching `build_log` line (see "Reading the build log" in `docs/HELPERS.md`).

## Known weaknesses
- Auto exposure ends around -3.2 EV in recent builds, so the stage 3 lights are roughly ten times too strong. The look is fine but the lights are harder to control and noisier. Fix by lowering the wattage guidance in stage 3.
- Camera and room depth: the AI sometimes puts the camera close to the back wall. Anything within `TALENT_DIST + 0.75` m of the camera counts as the talent zone, so shallow rooms lose furniture (`NO ROOM`) or whole bookcases. Rule 28 asks for the camera at least focus + 1.8 m from the back wall, but the AI does not always follow it.
- A chat AI may reserve small props before a bookcase. The guard then moves the bookcase or, failing that, builds it and logs a warning.
- Floor items are kept 0.15 m inside the room walls by `reserve()`, so bookcases and furniture never touch the wall. A run of bookcases stands a hand's width off the wall.
- The Boolean opening only cuts wall pieces that are meshes in a `Shell` collection or named wall, panel, backer, skirting, baseboard, dado, plaster, cornice, brick, slat, tile or concrete. A wall made of something else is not cut and the door falls back to surface-mounted.
- The wall finishes are procedural. They add variety but still read as CG up close. Plants (one leaf shape), sconces and lamps are the same in every room, and light is the same warm tone everywhere.
- Panel seams render as thin black lines that look harsh in some renders.
- Walls cover most of the frame and still look like clean CG.
- Output varies by chat AI. Helpers tolerate sloppy calls but cannot fix missing intent. Failure examples seen: assigning a 3-value colour to a node socket, writing `bpy.mathutils`, building lights in stage 3 and moving the fixture in stage 4.
- Name-based detection (props, fixtures, wall fixtures, shelves) misses unusual names.
- Compositor effects and some node socket names differ on Blender 5.x. They fail soft with a message.
- `display_unit()` stocks shelves with generic shapes (folded stacks, boxes, bottles, jars), not real products. A shop may need custom props.
- `nightstand()` has no lamp. The AI has to build the lamp and its light itself, using the returned top's `.location` and `props=False`.
- The furniture picker only asks for pieces. It cannot place them, so layout still depends on the AI's coordinates and `reserve()`.
- No automated Blender tests. See step 6.

## Feedback from the first multi-preset renders (Atrium, Boardroom, Library, Living room)
- Boardroom: chairs sat in a row with no table, facing sideways, and the door stuck out of the wall at an angle. Fixed by `chairs_around()`, quantity and arrangement settings, and `door()` snapping to the wall.
- Living room: gap between the wall and the door frame. Cause: `door()` reserved its spot as a floor item, so `reserve()` pushed it at least 0.15 m off the wall. Fixed with `reserve(wall=True)`.
- Library: only one bookcase and an odd layout. Fixed with a bookcase quantity and `bookcase_run()`, and a library look (trellis wallpaper, dark planks).
- Loft studio: vent not in the wall, and too similar to the Library. Fixed with `vent()` and the loft look (exposed brick, polished concrete, industrial furniture).
- All renders looked the same and a little uncanny: same panelled wall, tone, picture blobs and frames. Addressed by the finishes, palettes, picture patterns and frames. Not yet addressed: plant variety, sconces, light colour.
- The notes "Include images*" and "*Include original reference" were leftovers. The user did ask for the option to upload their own photos for the frames, which is now built.

## Next steps (priority order)
1. **Verify the unconfirmed list above** and fix whatever the log shows. Done when a rebuilt scene shows the desk clear of the shelf, chairs, sideboards, TV units, rugs and curtains in frame, and a `Light audit` line with no unexpected removals.
2. **Extend the furniture catalogue.** Living room, office, bedroom, cafe and retail pieces are written (see the unconfirmed list). Possible additions: a kitchen island, bar shelving behind a counter, a coat stand or hat rack, a reception desk, a cot or bunk bed, a vanity. Keep the same conventions: `facing`, `style`, `reserve()` inside the helper, `None` when there is no room, and add each piece to `ITEMS` and the relevant `PRE` lists in `index.html`.
3. **Lower the stage 3 light levels** so auto exposure lands near 0 EV.
4. **Declarative scene spec.** Have the AI return a JSON layout (room size, walls, windows, furniture list with positions, materials, lights) and have a fixed Python interpreter in the header build it. This removes most AI-written-code failures. Keep the current staged mode as a fallback.
5. **Blender version handling.** Log `bpy.app.version_string`, branch node and compositor code for 4.2, 4.5 and 5.x, add a version-specific self-test.
6. **Automated tests.** Add `tests/smoke.py` run with `blender -b -P`, and a GitHub Action that runs the helper self-test headless so regressions are caught without screenshots. `tests/stub_test.py` (stubbed `bpy`, no Blender) already checks the furniture helpers for syntax errors, bad mesh indices, open meshes, floating or sunken parts, footprint size and front/back orientation, and `tests/dom_test.js` checks the app's JavaScript. Both are in the repo. Still to do: the headless Blender smoke test and the GitHub Action that runs all of them.
7. **Photo-matched mode.** A step-zero prompt that asks the AI to extract palette, materials, proportions and a layout table from the user's photos, feeding the stages.
8. **Wall realism pass.** Optional Poly Haven plaster layered under procedural stains, decal-style scuffs and dust, subtle large-scale colour drift, skirting shadow lines, softer panel reveals.
9. **Post and camera.** Vignette, film grain, halation; verify the compositor path on 5.x; depth of field presets (f/2.8, f/4).
10. **Repair loop.** Paste `build_log` into the app and auto-generate a targeted repair prompt (which stage failed, which helper, last traceback line).
11. **Deliverables.** Presets for 4K stills, looping MP4, EXR with alpha; camera-move test.
12. **App housekeeping.** Split `index.html` into modules with a build script, export and import project JSON, version number shown in the UI.

## Working rules for any AI continuing this
- Edit `index.html`, then run `python tools/extract_python.py`.
- Syntax-check the JS and every Python block before handing over. Run `python tests/stub_test.py` and `node tests/dom_test.js` after any change to helpers or the UI, and add a case for every new helper. Blender cannot run in the chat sandbox.
- Say which stages the user must regenerate and which log line to check.
- Keep helpers tolerant of wrong keywords and non-string arguments.
- Do not claim something works in Blender unless the user's log or render confirms it.
- Prefer fixing a problem in the tool (a helper or a runner check) over asking the user to fix it in Blender. The team using this tool cannot edit scenes by hand.
- When a render shows a problem, ask for the `build_log` before guessing. The `Light audit`, `Clear zone` and `Layout` lines usually name the cause.
- Give the user a short, plain summary; they work from screenshots and logs.
