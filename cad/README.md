# CAD

`baldur.py` builds the fit-test base, lid, and printed knuckle hinge in build123d.
Phone and case sizes are parameters, so one model builds for the M55 and the S25 Ultra.

## Build

```bash
nix develop
uv sync
uv run cad/baldur.py m55    # or s25u
```

Output goes to `cad/build/<phone>/` as STEP and STL for each part.
The script prints each part's size and the closed thickness.

OCP, the CAD kernel under build123d, needs `libGL.so.1` and `libX11.so.6`.
The Nix dev shell puts them on `LD_LIBRARY_PATH`.

## Render

```bash
nix develop .#render -c uv run cad/render.py m55
```

`render.py` builds the scene with build123d and runs Blender Cycles headless with `blender_scene.py`.
It writes `hero.png`, `front.png`, `side.png`, and `closed.png` to `cad/build/<phone>/`.
Add `--views hero` to render one view, or `--samples 32` for a quick draft.
The phone, screens, and controls are stand-ins. The screen images are generated pixel art.

## What the fit print checks

- Hinge swing and friction, with an M3 bolt as the pin.
- Magnet ring hold, with one ring on the phone side of the lid. Check that an outer accessory still holds through the 1 mm web.
- Camera cutout position. The bump sits inside the cutout. The M55 camera position is an estimate; measure the phone and update `M55` first.
- Thumb reach to the stick wells, D-pad, face buttons, and the Select, Home, Start row.
- Closed thickness: 21.5 mm for the M55 and 22.5 mm for the S25 Ultra estimate, close to a DS Lite.
  The 9.5 mm base only holds electronics with the bare panel from the Phase 4 display PCB.

The base underside is open to save material.
Button and D-pad pockets are 2 mm markers, not working buttons.
Shoulder buttons and the USB-C plug slider are not modeled yet.

## Printing

Send the STL files to the print service in PETG, 0.2 mm layers, 20% infill.
Print the base top side up and the lid magnet side down.
