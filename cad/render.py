"""Render mockup images of Baldur in Blender Cycles.

This script builds the scene meshes with build123d (the printed parts plus
stand-ins for the phone and controls), draws placeholder screen images, and
then runs Blender headless with blender_scene.py.

Usage, inside `nix develop .#render`:
    uv run cad/render.py [m55|s25u] [--samples N]
"""

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
from build123d import Align, Axis, Box, Cylinder, Location, Part, export_stl, fillet
from PIL import Image, ImageDraw

import baldur as b

HERE = Path(__file__).parent


def _box(sx: float, sy: float, sz: float, x: float, y: float, z0: float) -> Part:
    return Location((x, y, z0)) * Box(sx, sy, sz, align=(Align.CENTER, Align.CENTER, Align.MIN))


def _cap(d: float, h: float, x: float, y: float, z0: float, round_r: float) -> Part:
    cap = Location((x, y, z0)) * Cylinder(d / 2, h, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return fillet(cap.edges().group_by(Axis.Z)[-1], round_r)


def _phone_body(phone: b.Phone, z0: float) -> Part:
    body = _box(phone.case_l, phone.case_w, phone.case_d, 0, 0, z0)
    body = fillet(body.edges().filter_by(Axis.Z), 8)
    return fillet(body.edges().group_by(Axis.Z)[0] + body.edges().group_by(Axis.Z)[-1], 1.5)


def _dpad(arm: float, w: float, h: float, x: float, y: float, z0: float) -> Part:
    cross = _box(arm, w, h, x, y, z0) + _box(w, arm, h, x, y, z0)
    try:
        cross = fillet(cross.edges().filter_by(Axis.Z), 1.0)
        return fillet(cross.edges().group_by(Axis.Z)[-1], 0.5)
    except ValueError:
        return cross


def build_scene(phone: b.Phone, lay: b.Layout, out: Path) -> dict:
    """Export meshes in the closed pose and describe how Blender should place them."""
    parts = b.build(phone, lay)
    top = lay.base_t
    length = phone.case_l + 2 * lay.margin
    side_x = lay.panel_module / 2 + (length / 2 - lay.panel_module / 2) / 2
    menu_y = -(phone.case_w / 2 + lay.margin) - lay.chin / 2
    phone_z0 = top + lay.closed_gap

    meshes: list[tuple[str, Part, str, bool]] = [
        ("base", parts["base"], "shell", False),
        ("lid", parts["lid"], "lid", True),
        ("phone", _phone_body(phone, phone_z0), "phone", True),
        ("panel", _box(lay.panel_module, lay.panel_module, lay.panel_depth - 0.6, 0, 0, top - lay.panel_depth), "glass", False),
        ("stick_l", _cap(17, 2.6, -side_x, lay.pad_y, top - lay.pad_depth + 1, 0.9), "rubber", False),
        ("stick_r", _cap(17, 2.6, side_x, -lay.pad_y, top - lay.pad_depth + 1, 0.9), "rubber", False),
        ("dpad", _dpad(lay.dpad_arm - 1, lay.dpad_w - 1, 2.2, -side_x, -lay.pad_y, top - 1.6), "button", False),
    ]
    for i, (dx, dy) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
        x, y = side_x + dx * lay.face_pitch, lay.pad_y + dy * lay.face_pitch
        meshes.append((f"face_{i}", _cap(lay.face_d - 0.6, 2.2, x, y, top - 1.6, 1.0), "button", False))
    for i in (-1, 0, 1):
        meshes.append((f"menu_{i + 1}", _cap(lay.menu_d - 0.6, 1.8, i * lay.menu_pitch, menu_y, top - 1.6, 0.5), "button", False))

    objects = []
    for name, part, material, hinged in meshes:
        path = out / f"{name}.stl"
        export_stl(part, str(path), tolerance=0.02, angular_tolerance=0.1)
        objects.append({"name": name, "stl": path.name, "material": material, "hinged": hinged})

    axis_y, axis_z = b.hinge_axis(phone, lay)
    top_w, top_h = phone.case_l - 9, phone.case_w - 7
    return {
        "objects": objects,
        "hinge": {"y": axis_y, "z": axis_z},
        "screens": [
            # The top screen faces down in the closed pose.
            {"name": "screen_top", "image": "screen_top.png", "size": [top_w, top_h], "center": [0, 0, phone_z0 - 0.05], "face_down": True, "hinged": True},
            {"name": "screen_bottom", "image": "screen_bottom.png", "size": [72, 72], "center": [0, 0, top - 0.55], "face_down": False, "hinged": False},
        ],
        "target": [0, 0, top],
    }


def _upscale(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    return img.resize(size, Image.NEAREST)


def draw_top_screen(path: Path, size: tuple[int, int]) -> None:
    """Pixel-art landscape at 22:10, standing in for a game on the phone screen."""
    w, h = 220, 100
    rng = np.random.default_rng(7)
    sky = np.linspace([255, 170, 110], [70, 60, 140], h).astype(np.uint8)
    img = np.repeat(sky[:, None, :], w, axis=1)
    pic = Image.fromarray(img)
    d = ImageDraw.Draw(pic)
    d.ellipse((150, 22, 176, 48), fill=(255, 228, 150))
    for base_y, color, rough in ((62, (95, 70, 130), 3), (72, (60, 95, 110), 2), (82, (40, 120, 80), 1)):
        heights = np.cumsum(rng.integers(-rough, rough + 1, w)) + base_y
        heights = np.clip(heights, base_y - 18, h - 4)
        for x, y in enumerate(heights):
            d.line((x, int(y), x, h), fill=color)
    for x in range(8, w, 23):
        y = 86 + rng.integers(-2, 3)
        d.rectangle((x + 2, y, x + 3, y + 6), fill=(70, 45, 30))
        d.polygon(((x - 1, y + 1), (x + 3, y - 8), (x + 7, y + 1)), fill=(30, 90, 55))
    d.rectangle((96, 78, 101, 85), fill=(240, 240, 240))  # the player
    d.rectangle((97, 75, 100, 78), fill=(250, 200, 160))
    for i in range(5):  # hearts
        x = 6 + i * 9
        d.polygon(((x, 7), (x + 3, 4), (x + 4, 5), (x + 5, 4), (x + 8, 7), (x + 4, 11)), fill=(230, 60, 80))
    d.text((150, 3), "004210", fill=(255, 255, 255))
    _upscale(pic, size).save(path)


def draw_bottom_screen(path: Path, size: int) -> None:
    """Map and item bar, standing in for the touch screen."""
    n = 96
    rng = np.random.default_rng(3)
    pic = Image.new("RGB", (n, n), (24, 28, 40))
    d = ImageDraw.Draw(pic)
    tile = 8
    for ty in range(0, 72, tile):
        for tx in range(0, n, tile):
            water = (tx // tile + ty // tile * 2) % 7 == 0 or rng.random() < 0.08
            color = (50, 110, 190) if water else (70, 150 + int(rng.integers(0, 25)), 80)
            d.rectangle((tx + 1, ty + 1, tx + tile - 1, ty + tile - 1), fill=color)
    d.line(((4, 60), (30, 44), (52, 46), (76, 20), (90, 14)), fill=(225, 200, 140), width=3)
    d.ellipse((47, 40, 56, 49), fill=(240, 80, 80), outline=(255, 255, 255))
    for i in range(4):  # item slots
        x = 6 + i * 22
        d.rounded_rectangle((x, 76, x + 18, 92), 3, fill=(52, 58, 80), outline=(140, 150, 190))
        d.ellipse((x + 5, 80, x + 13, 88), fill=[(250, 210, 80), (120, 220, 255), (240, 120, 200), (160, 240, 140)][i])
    _upscale(pic, (size, size)).save(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("phone", nargs="?", default="m55", choices=sorted(b.PHONES))
    parser.add_argument("--samples", type=int, default=128)
    parser.add_argument("--views", nargs="*", default=[], help="hero, front, side, closed; default all")
    args = parser.parse_args()

    phone = b.PHONES[args.phone]
    lay = b.Layout()
    out = HERE / "build" / phone.name
    scene_dir = out / "scene"
    scene_dir.mkdir(parents=True, exist_ok=True)

    scene = build_scene(phone, lay, scene_dir)
    draw_top_screen(scene_dir / "screen_top.png", (2200, 1000))
    draw_bottom_screen(scene_dir / "screen_bottom.png", 1024)
    scene["open_deg"] = -150
    scene["samples"] = args.samples
    scene["views"] = args.views
    scene["out_dir"] = str(out)
    (scene_dir / "scene.json").write_text(json.dumps(scene, indent=2))

    subprocess.run(
        ["blender", "-b", "--factory-startup", "-P", str(HERE / "blender_scene.py"), "--", str(scene_dir / "scene.json")],
        check=True,
    )


if __name__ == "__main__":
    main()
