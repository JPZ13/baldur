# Baldur

A clamshell controller that turns a Samsung phone into a dual-screen handheld, like the AYN Thor.
The phone is the top screen.
The base holds a 4" touch screen and the controls.

![Baldur mockup: Galaxy M55 on the lid, open at 150 degrees](docs/images/hero.png)

The phone sticks to the lid with MagSafe (a Qi2 magnet case).
The lid folds closed so the phone lies face down on the base.
One USB-C cable carries video to the bottom screen and controls back to the phone.

## Status

Design phase.
See [docs/design.md](docs/design.md) for decisions and open questions, and [docs/research.md](docs/research.md) for sources.

## Layout

- `docs/`: design decisions and research.
- `cad/`: shell, lid, and hinge models in build123d.
- `hardware/`: LibrePCB projects.

## Tools

`nix develop` opens a shell with every tool below plus uv.
`nix develop .#render` opens a smaller shell with only uv and Blender, for headless renders.

- [LibrePCB](https://librepcb.org) for schematics and PCB layout. Export the board as STEP for fit checks.
- [build123d](https://github.com/gumyr/build123d) for the printed parts. Exports STEP and STL.
- [FreeCAD](https://www.freecad.org) to load the PCB STEP and the shell together and check clearances.
- [Blender](https://www.blender.org) to render mockup images.
- Local print service for parts. Send STEP or STL, and name the material and layer height.
