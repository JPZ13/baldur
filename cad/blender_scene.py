"""Blender side of render.py: materials, lights, camera, and Cycles renders.

Runs inside Blender: blender -b --factory-startup -P blender_scene.py -- scene.json
"""

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

MM = 0.001

MATERIALS = {
    # name: (base color, roughness, coat)
    "shell": ((0.86, 0.85, 0.82), 0.48, 0.0),
    "lid": ((0.74, 0.76, 0.79), 0.42, 0.0),
    "phone": ((0.03, 0.03, 0.035), 0.3, 0.6),
    "glass": ((0.01, 0.01, 0.012), 0.05, 1.0),
    "rubber": ((0.05, 0.05, 0.055), 0.75, 0.0),
    "button": ((0.09, 0.09, 0.1), 0.35, 0.2),
}
# Printed parts get a small bevel so edges catch the light like a finished shell.
BEVELED = {"shell", "lid", "glass"}

VIEWS = [
    # name, lid open, azimuth, elevation, distance (m), target (mm)
    ("hero", True, -58, 22, 0.48, (0, 14, 28)),
    ("front", True, -90, 30, 0.46, (0, 12, 30)),
    ("side", True, -18, 10, 0.5, (0, 20, 25)),
    ("closed", False, -52, 30, 0.38, (0, 0, 10)),
]


def make_material(name: str, color, roughness: float, coat: float) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Coat Weight"].default_value = coat
    return mat


def screen_material(name: str, image_path: Path) -> bpy.types.Material:
    # A light coat only, so reflections of the lid do not wash out the image.
    mat = make_material(name, (0, 0, 0), 0.15, 0.12)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.1
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(image_path))
    tex.interpolation = "Closest"  # keep the pixel art crisp
    bsdf = nodes["Principled BSDF"]
    links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.0
    return mat


def import_mesh(path: Path, mat: bpy.types.Material, bevel: bool) -> bpy.types.Object:
    bpy.ops.wm.stl_import(filepath=str(path), global_scale=MM)
    obj = bpy.context.selected_objects[0]
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(35))
    me.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width = 0.5 * MM
        mod.segments = 3
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(40)
        mod.harden_normals = True
    return obj


def add_screen(spec: dict, scene_dir: Path) -> bpy.types.Object:
    center = Vector(spec["center"]) * MM
    bpy.ops.mesh.primitive_plane_add(size=1, location=center)
    obj = bpy.context.active_object
    obj.name = spec["name"]
    obj.scale = (spec["size"][0] * MM, spec["size"][1] * MM, 1)
    if spec["face_down"]:
        obj.rotation_euler.x = math.pi
    obj.data.materials.append(screen_material(spec["name"], scene_dir / spec["image"]))
    return obj


def add_area_light(name: str, loc, size: float, power: float, target: bpy.types.Object) -> None:
    data = bpy.data.lights.new(name, "AREA")
    data.size = size
    data.energy = power
    light = bpy.data.objects.new(name, data)
    light.location = loc
    bpy.context.collection.objects.link(light)
    track = light.constraints.new("TRACK_TO")
    track.target = target


def setup_world_and_floor() -> None:
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    dim = nodes["Background"]
    dim.inputs["Color"].default_value = (0.9, 0.9, 0.93, 1)
    dim.inputs["Strength"].default_value = 0.08
    # The camera sees a light backdrop; everything else gets the dim fill.
    backdrop = nodes.new("ShaderNodeBackground")
    backdrop.inputs["Color"].default_value = (0.8, 0.8, 0.82, 1)
    path = nodes.new("ShaderNodeLightPath")
    mix = nodes.new("ShaderNodeMixShader")
    links.new(path.outputs["Is Camera Ray"], mix.inputs["Fac"])
    links.new(dim.outputs["Background"], mix.inputs[1])
    links.new(backdrop.outputs["Background"], mix.inputs[2])
    links.new(mix.outputs["Shader"], nodes["World Output"].inputs["Surface"])
    bpy.context.scene.world = world

    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.0002))
    floor = bpy.context.active_object
    floor.data.materials.append(make_material("floor", (0.62, 0.62, 0.64), 0.85, 0.0))
    # Only the shadows show, over the plain backdrop, so the far floor never darkens.
    floor.is_shadow_catcher = True


def setup_render(samples: int) -> None:
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1200
    scene.render.image_settings.file_format = "PNG"


def main() -> None:
    scene_path = Path(sys.argv[sys.argv.index("--") + 1])
    scene_dir = scene_path.parent
    spec = json.loads(scene_path.read_text())

    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_render(spec["samples"])
    setup_world_and_floor()

    mats = {name: make_material(name, *values) for name, values in MATERIALS.items()}
    pivot = bpy.data.objects.new("hinge", None)
    pivot.location = (0, spec["hinge"]["y"] * MM, spec["hinge"]["z"] * MM)
    bpy.context.collection.objects.link(pivot)
    bpy.context.view_layer.update()

    hinged = []
    for o in spec["objects"]:
        obj = import_mesh(scene_dir / o["stl"], mats[o["material"]], o["material"] in BEVELED)
        if o["hinged"]:
            hinged.append(obj)
    for s in spec["screens"]:
        obj = add_screen(s, scene_dir)
        if s["hinged"]:
            hinged.append(obj)
    bpy.context.view_layer.update()
    for obj in hinged:
        obj.parent = pivot
        obj.matrix_parent_inverse = pivot.matrix_world.inverted()

    target = bpy.data.objects.new("target", None)
    bpy.context.collection.objects.link(target)
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.lens = 60
    bpy.context.collection.objects.link(cam)
    cam.constraints.new("TRACK_TO").target = target
    bpy.context.scene.camera = cam

    add_area_light("key", (-0.28, -0.36, 0.48), 0.4, 9, target)
    add_area_light("fill", (0.38, -0.22, 0.22), 0.6, 3, target)
    add_area_light("rim", (0.1, 0.48, 0.36), 0.3, 7, target)

    out_dir = Path(spec["out_dir"])
    for name, is_open, azim, elev, dist, tgt in VIEWS:
        if spec["views"] and name not in spec["views"]:
            continue
        pivot.rotation_euler.x = math.radians(spec["open_deg"] if is_open else 0)
        target.location = Vector(tgt) * MM
        az, el = math.radians(azim), math.radians(elev)
        cam.location = target.location + dist * Vector(
            (math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))
        )
        bpy.context.scene.render.filepath = str(out_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"wrote {out_dir / name}.png")


main()
