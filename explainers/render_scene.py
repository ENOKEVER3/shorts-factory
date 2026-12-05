"""Optional Blender draft generator; never imported by scheduled publishing.

blender --background --python explainers/render_scene.py -- --scene blood_flow --out /tmp/cutaway
Outputs frames and an unapproved provenance manifest, not a publication approval.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

SCENES = ('blood_flow', 'cavitation_joint', 'peristalsis_stomach', 'catalase_foam',
          'alveoli_expansion', 'plug_door_pressure', 'mars_entry', 'earth_dynamo',
          'submarine_pressure')


def settings(scene: str, preset: str = 'preview', engine: str = 'eevee', samples: int = 16,
             look: str = 'polished') -> dict:
    if (scene not in SCENES or preset not in {'preview', 'final'}
            or engine not in {'eevee', 'cycles'} or look not in {'draft', 'polished'}):
        raise ValueError('Unsupported scene or preset')
    if not 1 <= samples <= 256:
        raise ValueError('Samples must be between 1 and 256')
    return {'scene': scene, 'width': 540 if preset == 'preview' else 1080,
            'height': 960 if preset == 'preview' else 1920, 'fps': 30, 'frames': 120,
            'engine': engine, 'samples': samples, 'look': look,
            'denoise': preset == 'final' or look == 'polished'}


def red_cell_height(radius: float) -> float:
    """Normalized symmetric biconcave schematic, not a patient-specific mesh."""
    if not 0 <= radius <= 1:
        raise ValueError('Normalized radius must be between zero and one')
    return math.sqrt(max(0, 1 - radius * radius)) * (.24 + .76 * radius * radius)


def build(scene_name: str, destination: Path, preset: str, engine: str = 'eevee', samples: int = 16,
          look: str = 'polished', still_frame: int | None = None):
    import bpy
    from mathutils import Vector
    spec = settings(scene_name, preset, engine, samples, look)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES' if engine == 'cycles' else 'BLENDER_EEVEE_NEXT'
    if engine == 'cycles':
        scene.cycles.device = 'CPU'
        scene.cycles.samples = samples
        scene.cycles.use_denoising = spec['denoise']
        if spec['denoise']:
            scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    else:
        scene.eevee.taa_render_samples = samples
    scene.render.resolution_x, scene.render.resolution_y = spec['width'], spec['height']
    scene.render.resolution_percentage = 100
    scene.render.fps = spec['fps']
    scene.frame_start, scene.frame_end = 1, spec['frames']
    scene.world.color = (.025, .025, .03)
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = str(destination / 'frame_')
    scene.view_settings.view_transform = 'AgX'

    def material(name, color, metallic=0, organic=False):
        mat = bpy.data.materials.new(name)
        mat.diffuse_color = (*color, 1)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get('Principled BSDF')
        bsdf.inputs['Base Color'].default_value = (*color, 1)
        bsdf.inputs['Roughness'].default_value = .32
        bsdf.inputs['Metallic'].default_value = metallic
        if look == 'polished':
            bsdf.inputs['Roughness'].default_value = .24 if organic else .3
            bsdf.inputs['Coat Weight'].default_value = .22 if organic else .08
            bsdf.inputs['Coat Roughness'].default_value = .2
            if organic:
                bsdf.inputs['Subsurface Weight'].default_value = .12
                bsdf.inputs['Subsurface Radius'].default_value = (1, .35, .2)
                bsdf.inputs['Subsurface Scale'].default_value = .07
                noise = mat.node_tree.nodes.new('ShaderNodeTexNoise')
                noise.inputs['Scale'].default_value = 24
                bump = mat.node_tree.nodes.new('ShaderNodeBump')
                bump.inputs['Strength'].default_value = .12
                bump.inputs['Distance'].default_value = .015
                mat.node_tree.links.new(noise.outputs['Fac'], bump.inputs['Height'])
                mat.node_tree.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
        return mat

    tissue = material('Tissue', (.55, .12, .17), organic=True)
    bone = material('Bone', (.83, .85, .78))
    fluid = material('Fluid and gas schematic', (.13, .62, .72), .15)
    cellmat = material('Red cells', (.7, .025, .07), organic=True)
    metal = material('Mechanical structure', (.48, .53, .58), .6)

    def sphere(name, location, scale, mat):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, location=location)
        obj = bpy.context.object
        obj.name, obj.scale = name, scale
        obj.data.materials.append(mat)
        bpy.ops.object.shade_smooth()
        return obj

    def key(obj, frame, location=None, scale=None):
        if location is not None:
            obj.location = location
            obj.keyframe_insert(data_path='location', frame=frame)
        if scale is not None:
            obj.scale = scale
            obj.keyframe_insert(data_path='scale', frame=frame)

    def ring(location, radius=1.2, thickness=.16, mat=tissue):
        bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=20,
            location=location, major_radius=radius, minor_radius=thickness)
        obj = bpy.context.object
        obj.rotation_euler.x = math.pi / 2
        obj.data.materials.append(mat)
        bpy.ops.object.shade_smooth()
        return obj

    physics_title = None
    if scene_name in {'mars_entry', 'earth_dynamo', 'submarine_pressure'}:
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from physics_scenes import build as build_physics
        physics_title = build_physics(scene_name, sphere, key, material)
    elif scene_name == 'blood_flow':
        for y in range(-4, 5):
            ring((0, y * .5, 0))
        for i in range(14):
            x = math.sin(i * 2.4) * .7
            y = -1.8 + i * .25
            obj = sphere('Red cell schematic', (x, y, math.cos(i) * .5), (.32, .32, .12), cellmat)
            if look == 'polished':
                for vertex in obj.data.vertices:
                    r = min(1, math.hypot(vertex.co.x, vertex.co.y))
                    vertex.co.z = math.copysign(red_cell_height(r), vertex.co.z)
                obj.data.update()
            key(obj, 1, location=tuple(obj.location))
            key(obj, 120, location=(x, y + .3, math.cos(i) * .5))
    elif scene_name == 'cavitation_joint':
        top = sphere('Joint surface upper', (0, 0, .85), (1.35, 1, .6), bone)
        bottom = sphere('Joint surface lower', (0, 0, -.85), (1.35, 1, .6), bone)
        cavity = sphere('Fluid cavity', (0, 0, 0), (.01, .01, .01), fluid)
        key(top, 1, location=(0, 0, .7)); key(top, 50, location=(0, 0, 1.1))
        key(bottom, 1, location=(0, 0, -.7)); key(bottom, 50, location=(0, 0, -1.1))
        key(cavity, 1, scale=(.01, .01, .01)); key(cavity, 50, scale=(.45, .45, .28))
        key(cavity, 120, scale=(.45, .45, .28))
    elif scene_name == 'peristalsis_stomach':
        for i in range(18):
            obj = ring((0, -3 + i * .35, 0), .8, .13)
            for frame in range(1, 121, 4):
                squeeze = 1 - .3 * math.exp(-((i - (frame / 120 * 17)) / 2) ** 2)
                key(obj, frame, scale=(squeeze, squeeze, 1))
        bolus = sphere('Food bolus', (0, -2.5, 0), (.45, .6, .45), bone)
        key(bolus, 1, location=(0, -2.5, 0)); key(bolus, 120, location=(0, 2.5, 0))
    elif scene_name == 'catalase_foam':
        ring((0, 0, 0), 1.7, .1, metal)
        for i in range(10):
            obj = sphere('Oxygen bubble', (math.sin(i * 2) * 1.2, math.cos(i * 2) * .8, -.7), (.08, .08, .08), fluid)
            key(obj, 1, scale=(.05, .05, .05))
            key(obj, 80, location=(math.sin(i * 2) * 1.2, math.cos(i * 2) * .8, 1.5), scale=(.2, .2, .2))
        sphere('Catalase schematic', (0, 0, -.4), (.6, .4, .35), tissue)
    elif scene_name == 'alveoli_expansion':
        for i in range(9):
            obj = sphere('Air sac schematic', (math.sin(i * 2) * 1.1, math.cos(i * 2) * .9, (i % 3 - 1) * .7), (.45, .45, .45), tissue)
            key(obj, 1, scale=(.45, .45, .45)); key(obj, 120, scale=(.65, .65, .65))
    else:
        for x in [-1.2, 1.2]:
            bpy.ops.mesh.primitive_cube_add(location=(x, 0, 0), scale=(.15, .35, 2))
            bpy.context.object.data.materials.append(metal)
        bpy.ops.mesh.primitive_cube_add(location=(0, -.5, 0), scale=(1.15, .12, 1.85))
        door = bpy.context.object; door.data.materials.append(bone)
        key(door, 1, location=(0, -.5, 0)); key(door, 50, location=(0, -.1, 0))
        for x in [-.6, 0, .6]:
            bpy.ops.mesh.primitive_cone_add(radius1=.16, depth=.6, location=(x, -1, 0), rotation=(math.pi / 2, 0, 0))
            bpy.context.object.data.materials.append(fluid)

    bpy.ops.object.camera_add(location=(7, -11, 6))
    camera = bpy.context.object
    camera.rotation_euler = (Vector((0, 0, 0)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.type = 'ORTHO'; camera.data.ortho_scale = 10
    scene.camera = camera
    lights = [((4, -5, 7), 1500, 5, (1, 1, 1)), ((-4, 2, 4), 1100, 4, (1, 1, 1))]
    if look == 'polished':
        lights = [((4, -5, 7), 1200, 5, (1, .88, .8)),
                  ((-4, -2, 3), 700, 4, (.7, .83, 1)),
                  ((2, 4, 5), 1600, 3, (.8, .92, 1))]
    for location, energy, size, color in lights:
        bpy.ops.object.light_add(type='AREA', location=location)
        light = bpy.context.object; light.data.energy, light.data.shape, light.data.size = energy, 'DISK', size
        light.data.color = color
        light.rotation_euler = (-light.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.text_add()
    label = bpy.context.object
    label.data.body = 'SCIENTIFIC ILLUSTRATION\nSimplified • not to scale'
    label.data.align_x = 'CENTER'; label.data.size = .23
    label.rotation_euler = camera.rotation_euler
    label.location = camera.location + camera.rotation_euler.to_matrix() @ Vector((0, -3.9, -10))
    label.data.materials.append(bone)
    if physics_title:
        bpy.ops.object.text_add()
        title = bpy.context.object
        title.data.body = physics_title
        title.data.align_x = 'CENTER'; title.data.size = .2
        title.rotation_euler = camera.rotation_euler
        title.location = camera.location + camera.rotation_euler.to_matrix() @ Vector((0, 3.5, -10))
        title.data.materials.append(bone)
    bpy.ops.wm.save_as_mainfile(filepath=str(destination / f'{scene_name}.blend'))
    if still_frame is None:
        bpy.ops.render.render(animation=True)
    else:
        scene.frame_set(still_frame)
        scene.render.filepath = str(destination / f'still_{still_frame:04d}.png')
        bpy.ops.render.render(write_still=True)
    return spec


def main():
    import sys, time
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--scene', choices=SCENES, required=True)
    parser.add_argument('--preset', choices=['preview', 'final'], default='preview')
    parser.add_argument('--engine', choices=['eevee', 'cycles'], default='eevee')
    parser.add_argument('--samples', type=int, default=16)
    parser.add_argument('--look', choices=['draft', 'polished'], default='polished')
    parser.add_argument('--still-frame', type=int, choices=range(1, 121), metavar='1..120')
    parser.add_argument('--out', type=Path, required=True)
    opt = parser.parse_args(args)
    opt.out.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    spec = build(opt.scene, opt.out, opt.preset, opt.engine, opt.samples, opt.look, opt.still_frame)
    (opt.out / 'draft.json').write_text(json.dumps({**spec, 'render_seconds': round(time.monotonic() - started, 2),
        'approved': False, 'rendered_frames': 1 if opt.still_frame is not None else spec['frames'],
        'still_frame': opt.still_frame, 'rights': 'Original procedural geometry, no external assets',
        'status': 'draft — scientific and visual review required'}, indent=2))


if __name__ == '__main__':
    main()