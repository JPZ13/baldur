"""Fit-test parts for Baldur: base slab, lid, and a printed knuckle hinge.

Units are mm. Parts are built in the closed position: the base sits on z=0,
the phone lies screen down on the base, and the lid lies on the phone's back.
The phone's long edge runs along X. The hinge is on the +Y edge.
The phone's top (camera end) points to -X, so its USB-C port is at +X and the
top-left camera lands at the front, away from the hinge.

Usage: uv run cad/baldur.py [m55|s25u]
"""

import sys
from dataclasses import dataclass
from pathlib import Path

from build123d import (
    Align,
    Axis,
    Box,
    Cylinder,
    Location,
    Part,
    Rot,
    export_step,
    export_stl,
)


@dataclass(frozen=True)
class Phone:
    name: str
    case_l: float  # along X
    case_w: float  # along Y
    case_d: float  # case body, without the camera bump
    bump_d: float  # camera bump past the case back; sits inside the lid cutout
    camera_l: float
    camera_w: float
    camera_x: float  # cutout center, from the case center
    camera_y: float


# Case size and bump measured by J.P. The camera cutout is estimated from the
# top-left lens layout, about 7 mm in from the case edges; measure before printing.
M55 = Phone("m55", 167, 78, 10, 1, camera_l=46, camera_w=24, camera_x=-53.5, camera_y=-21)
# Phone size plus 3.5 mm per axis until the real case arrives. Bump is a guess.
S25U = Phone("s25u", 166.3, 81.1, 11, 2, camera_l=46, camera_w=26, camera_x=-53.2, camera_y=-21.5)
PHONES = {p.name: p for p in (M55, S25U)}


@dataclass(frozen=True)
class Layout:
    margin: float = 1.5  # base and lid overhang past the case on each side
    chin: float = 9.0  # extra base depth at the front for Select, Home, Start
    base_t: float = 9.5  # needs the bare panel from the Phase 4 display PCB
    lid_t: float = 2.0
    closed_gap: float = 0.0  # the case lip keeps the screen off the base
    panel_module: float = 77.0
    panel_depth: float = 4.0
    pad_d: float = 24.0  # 3DS circle pad well
    pad_depth: float = 4.0
    pad_y: float = 18.0  # upper and lower controls sit this far from the lid center line
    button_depth: float = 2.0  # markers only; real buttons come with the PCB
    dpad_arm: float = 22.0
    dpad_w: float = 8.0
    face_d: float = 6.5
    face_pitch: float = 9.0
    menu_d: float = 4.0
    menu_pitch: float = 14.0
    ring_od: float = 56.0
    ring_id: float = 44.0
    ring_depth: float = 1.0
    ring_x: float = 0.0
    hinge_span: float = 120.0  # leaves the back corners free for shoulder buttons
    ear_w: float = 18.0  # base hinge ears at each end of the span, like the 3DS
    knuckle_gap: float = 0.4
    pin_d: float = 3.2  # M3 bolt; tighten it for friction until the real hinges arrive
    wall: float = 2.5
    top_skin: float = 6.0  # deeper than the panel pocket and the stick wells


def lid_heights(phone: Phone, lay: Layout) -> tuple[float, float]:
    """Bottom and top Z of the lid when closed."""
    z0 = lay.base_t + lay.closed_gap + phone.case_d + max(0.0, phone.bump_d - lay.lid_t)
    return z0, z0 + lay.lid_t


def hinge_axis(phone: Phone, lay: Layout) -> tuple[float, float]:
    """Y and Z of the hinge axis, which runs along X."""
    _, lid_z1 = lid_heights(phone, lay)
    r = (lid_z1 - lay.base_t) / 2
    return phone.case_w / 2 + lay.margin + r, lay.base_t + r


def build(phone: Phone, lay: Layout) -> dict[str, Part]:
    length = phone.case_l + 2 * lay.margin
    lid_w = phone.case_w + 2 * lay.margin
    base_w = lid_w + lay.chin
    back = lid_w / 2

    lid_z0, lid_z1 = lid_heights(phone, lay)
    axis_y, axis_z = hinge_axis(phone, lay)
    r = axis_z - lay.base_t

    # The base runs back under the hinge so the back edge is one clean line.
    base = Location((0, -back - lay.chin, 0)) * Box(
        length, base_w + 2 * r, lay.base_t, align=(Align.CENTER, Align.MIN, Align.MIN)
    )
    lid = Location((0, 0, lid_z0)) * Box(
        length, lid_w, lay.lid_t, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

    # Open underside keeps the fit print light; the real shell gets a bottom cover.
    base -= Location((0, -lay.chin / 2, 0)) * Box(
        length - 2 * lay.wall,
        base_w - 2 * lay.wall,
        lay.base_t - lay.top_skin,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    base -= _top_pocket(lay.panel_module, lay.panel_module, lay.panel_depth, 0, 0, lay.base_t)

    side_x = lay.panel_module / 2 + (length / 2 - lay.panel_module / 2) / 2
    base -= _well(lay.pad_d, lay.pad_depth, -side_x, lay.pad_y, lay.base_t)  # left stick
    base -= _well(lay.pad_d, lay.pad_depth, side_x, -lay.pad_y, lay.base_t)  # right stick
    base -= _top_pocket(lay.dpad_arm, lay.dpad_w, lay.button_depth, -side_x, -lay.pad_y, lay.base_t)
    base -= _top_pocket(lay.dpad_w, lay.dpad_arm, lay.button_depth, -side_x, -lay.pad_y, lay.base_t)
    for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        base -= _well(
            lay.face_d,
            lay.button_depth,
            side_x + dx * lay.face_pitch,
            lay.pad_y + dy * lay.face_pitch,
            lay.base_t,
        )
    menu_y = -back - lay.chin / 2
    for i in (-1, 0, 1):  # Select, Home, Start
        base -= _well(lay.menu_d, lay.button_depth, i * lay.menu_pitch, menu_y, lay.base_t)

    # One ring on the phone side; outer accessories hold through the web above it.
    ring_top = lid_z0 + lay.ring_depth
    lid -= _well(lay.ring_od, lay.ring_depth, lay.ring_x, 0, ring_top) - _well(
        lay.ring_id, lay.ring_depth, lay.ring_x, 0, ring_top
    )
    lid -= _top_pocket(phone.camera_l, phone.camera_w, lay.lid_t, phone.camera_x, phone.camera_y, lid_z1)

    # The barrel spans the closed stack, so the lid swings over the top. Two ears
    # on the base hold the pin; one wide barrel on the lid turns between them.
    # Past about 175 degrees the lid's back edge meets the ears, which acts as a stop.
    span0 = -lay.hinge_span / 2
    for x0 in (span0, -span0 - lay.ear_w):
        # Fuse the ear on its own first; its barrel only touches the base along a line.
        ear = _barrel(x0, lay.ear_w, axis_y, axis_z, r) + Location(
            (x0, back + lay.knuckle_gap, lay.base_t - 1)
        ) * Box(
            lay.ear_w,
            axis_y + r - back - lay.knuckle_gap,
            axis_z - lay.base_t + 1,
            align=(Align.MIN, Align.MIN, Align.MIN),
        )
        base += ear

    mid0 = span0 + lay.ear_w + lay.knuckle_gap
    mid_w = lay.hinge_span - 2 * (lay.ear_w + lay.knuckle_gap)
    base -= _barrel(mid0 - lay.knuckle_gap, mid_w + 2 * lay.knuckle_gap, axis_y, axis_z, r + lay.knuckle_gap)
    lid += _barrel(mid0, mid_w, axis_y, axis_z, r)
    lid += Location((mid0, back - 1, axis_z)) * Box(
        mid_w, axis_y - back + 1, lid_z1 - axis_z, align=(Align.MIN, Align.MIN, Align.MIN)
    )

    pin = Location((0, axis_y, axis_z)) * Rot(0, 90, 0) * Cylinder(lay.pin_d / 2, lay.hinge_span + 2)
    base -= pin
    lid -= pin

    return {"base": base, "lid": lid}


def _barrel(x0: float, width: float, axis_y: float, axis_z: float, r: float) -> Part:
    return Location((x0, axis_y, axis_z)) * Rot(0, 90, 0) * Cylinder(
        r, width, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )


def _top_pocket(sx: float, sy: float, depth: float, x: float, y: float, top: float) -> Part:
    return Location((x, y, top)) * Box(sx, sy, depth, align=(Align.CENTER, Align.CENTER, Align.MAX))


def _well(d: float, depth: float, x: float, y: float, top: float) -> Part:
    return Location((x, y, top)) * Cylinder(d / 2, depth, align=(Align.CENTER, Align.CENTER, Align.MAX))


def main() -> None:
    phone = PHONES[sys.argv[1] if len(sys.argv) > 1 else "m55"]
    parts = build(phone, Layout())
    out = Path(__file__).parent / "build" / phone.name
    out.mkdir(parents=True, exist_ok=True)
    for name, part in parts.items():
        if not part.is_valid:
            sys.exit(f"{name}: invalid solid")
        export_step(part, str(out / f"{name}.step"))
        export_stl(part, str(out / f"{name}.stl"))
        bb = part.bounding_box()
        print(f"{name}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, {part.volume / 1000:.1f} cm3")
    closed = max(p.bounding_box().max.Z for p in parts.values())
    print(f"closed thickness: {closed:.1f} mm")


if __name__ == "__main__":
    main()
