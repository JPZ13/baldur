# CAD

`baldur.py` builds the fit-test base, lid, and printed knuckle hinge in build123d.
Phone and case sizes are parameters, so one model builds for the M55 and the S25 Ultra.

## Build

```bash
uv sync
uv run cad/baldur.py m55    # or s25u
```

Output goes to `cad/build/<phone>/` as STEP and STL for each part.
The script prints each part's size and the closed thickness.

OCP, the CAD kernel under build123d, needs `libGL.so.1` and `libX11.so.6`.
On NixOS, put `libglvnd` and `libx11` on `LD_LIBRARY_PATH`, or enable `programs.nix-ld` with those libraries.

## What the fit print checks

- Hinge swing and friction, with an M3 bolt as the pin.
- Magnet ring hold, with a ring set into each face of the lid.
- Camera cutout position. The M55 camera numbers are estimates; measure the phone and update `M55` first.
- Thumb reach to the stick wells, D-pad, face buttons, and the Select, Home, Start row.
- Closed thickness, which is 30 mm with the current values.

The base underside is open to save material.
Button and D-pad pockets are 2 mm markers, not working buttons.
Shoulder buttons and the USB-C plug slider are not modeled yet.

## Printing

Send the STL files to the print service in PETG, 0.2 mm layers, 20% infill.
Print the base top side up and the lid magnet side down.
